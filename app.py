
import os, io, json, csv
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, flash, send_file, abort
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

ROOT = Path(__file__).resolve().parent
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "rosterguard-demo-change-this")
db_url = os.environ.get("DATABASE_URL", f"sqlite:///{ROOT / 'rosterguard.db'}")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+psycopg://", 1)
elif db_url.startswith("postgresql://") and "+psycopg" not in db_url:
    db_url = db_url.replace("postgresql://", "postgresql+psycopg://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True}
db = SQLAlchemy(app)

class Crew(db.Model):
    crew_id = db.Column(db.String(32), primary_key=True)
    role = db.Column(db.String(30), nullable=False)
    base = db.Column(db.String(8), nullable=False, index=True)
    aircraft_type = db.Column(db.String(12), nullable=False)
    is_reserve = db.Column(db.Boolean, nullable=False, default=False)
    reserve_rank = db.Column(db.Integer, nullable=False, default=0)
    prior_rest_hours = db.Column(db.Float, nullable=False, default=12)
    duty_hours_used = db.Column(db.Float, nullable=False, default=0)
    qualified = db.Column(db.Boolean, nullable=False, default=True)

class DutyBlock(db.Model):
    block_id = db.Column(db.String(20), primary_key=True)
    base = db.Column(db.String(8), nullable=False, index=True)
    aircraft_type = db.Column(db.String(12), nullable=False)
    report_time = db.Column(db.String(8), nullable=False)
    release_time = db.Column(db.String(8), nullable=False)
    block_duration_hours = db.Column(db.Float, nullable=False)
    flight_1 = db.Column(db.String(20), nullable=False)
    flight_2 = db.Column(db.String(20), nullable=False)
    assigned_captain = db.Column(db.String(32), db.ForeignKey("crew.crew_id"), nullable=False)
    assigned_first_officer = db.Column(db.String(32), db.ForeignKey("crew.crew_id"), nullable=False)

class Flight(db.Model):
    flight_id = db.Column(db.String(20), primary_key=True)
    block_id = db.Column(db.String(20), db.ForeignKey("duty_block.block_id"), nullable=False, index=True)
    origin = db.Column(db.String(8), nullable=False)
    destination = db.Column(db.String(8), nullable=False)
    departure = db.Column(db.String(8), nullable=False)
    arrival = db.Column(db.String(8), nullable=False)
    aircraft_type = db.Column(db.String(12), nullable=False)

class Scenario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    name = db.Column(db.String(100), nullable=False)
    unavailable_json = db.Column(db.Text, nullable=False)
    reserve_rank_limit = db.Column(db.Integer, nullable=False)
    delay_minutes = db.Column(db.Integer, nullable=False)
    max_duty_hours = db.Column(db.Float, nullable=False)
    min_rest_hours = db.Column(db.Float, nullable=False)
    scheduled_flights = db.Column(db.Integer, nullable=False)
    affected_blocks = db.Column(db.Integer, nullable=False)
    covered_flights = db.Column(db.Integer, nullable=False)
    exposed_flights = db.Column(db.Integer, nullable=False)
    reserves_deployed = db.Column(db.Integer, nullable=False)
    result_json = db.Column(db.Text, nullable=False)

def truth(v):
    return str(v).strip().lower() in ("true", "1", "yes", "y")

def seed_database():
    if Crew.query.first():
        return
    data_dir = ROOT / "data"
    crew_df = pd.read_csv(data_dir / "crew.csv")
    blocks_df = pd.read_csv(data_dir / "duty_blocks.csv")
    flights_df = pd.read_csv(data_dir / "flights.csv", dtype={"flight_id": str})
    for _, r in crew_df.iterrows():
        db.session.add(Crew(
            crew_id=str(r.crew_id), role=str(r.role), base=str(r.base),
            aircraft_type=str(r.aircraft_type), is_reserve=truth(r.is_reserve),
            reserve_rank=int(r.reserve_rank), prior_rest_hours=float(r.prior_rest_hours),
            duty_hours_used=float(r.duty_hours_used), qualified=truth(r.qualified)))
    db.session.flush()
    for _, r in blocks_df.iterrows():
        db.session.add(DutyBlock(
            block_id=str(r.block_id), base=str(r.base), aircraft_type=str(r.aircraft_type),
            report_time=str(r.report_time), release_time=str(r.release_time),
            block_duration_hours=float(r.block_duration_hours), flight_1=str(r.flight_1),
            flight_2=str(r.flight_2), assigned_captain=str(r.assigned_captain),
            assigned_first_officer=str(r.assigned_first_officer)))
    for _, r in flights_df.iterrows():
        db.session.add(Flight(
            flight_id=str(r.flight_id), block_id=str(r.block_id), origin=str(r.origin),
            destination=str(r.destination), departure=str(r.departure), arrival=str(r.arrival),
            aircraft_type=str(r.aircraft_type)))
    db.session.commit()

def simulate(unavailable, reserve_rank_limit, delay_minutes, max_duty, min_rest):
    crew_rows = Crew.query.order_by(Crew.crew_id).all()
    blocks = DutyBlock.query.order_by(DutyBlock.report_time, DutyBlock.block_id).all()
    flights = Flight.query.order_by(Flight.departure).all()
    crew_by_id = {c.crew_id:c for c in crew_rows}
    reserve_used = set()
    block_results = []
    for b in blocks:
        affected = b.assigned_captain in unavailable or b.assigned_first_officer in unavailable
        extra_delay = delay_minutes / 60.0 if affected else 0.0
        row = {
            "block_id": b.block_id, "base": b.base,
            "flights": f"{b.flight_1}, {b.flight_2}",
            "captain": b.assigned_captain, "first_officer": b.assigned_first_officer,
            "captain_status": "Original crew", "first_officer_status": "Original crew",
            "captain_replacement": "—", "first_officer_replacement": "—",
            "covered": True, "reason": "Original assignment available",
            "affected": affected
        }
        for role, assigned_id, status_key, replacement_key in [
            ("Captain", b.assigned_captain, "captain_status", "captain_replacement"),
            ("First Officer", b.assigned_first_officer, "first_officer_status", "first_officer_replacement")
        ]:
            if assigned_id in unavailable:
                candidates = [c for c in crew_rows if
                    c.role == role and c.base == b.base and c.aircraft_type == b.aircraft_type
                    and c.is_reserve and c.reserve_rank <= reserve_rank_limit
                    and c.qualified and c.prior_rest_hours >= min_rest
                    and (c.duty_hours_used + b.block_duration_hours + extra_delay) <= max_duty
                    and c.crew_id not in reserve_used]
                candidates.sort(key=lambda c:(c.reserve_rank,c.crew_id))
                if candidates:
                    chosen = candidates[0]
                    reserve_used.add(chosen.crew_id)
                    row[status_key] = "Standby assigned"
                    row[replacement_key] = chosen.crew_id
                else:
                    row[status_key] = "Uncovered"
                    row["covered"] = False
                    row["reason"] = "No eligible standby crew under selected assumptions"
            elif b.block_duration_hours + extra_delay > max_duty:
                row[status_key] = "Duty threshold risk"
                row["covered"] = False
                row["reason"] = "Illustrative duty threshold exceeded after delay"
        block_results.append(row)

    uncovered_blocks = sum(not r["covered"] for r in block_results)
    total_flights = len(flights)
    exposed_flights = sum(2 for r in block_results if not r["covered"])
    covered_flights = max(0, total_flights - exposed_flights)
    affected_blocks = sum(bool(r["affected"]) for r in block_results)
    deployed = [c for c in crew_rows if c.crew_id in reserve_used]
    flight_results = []
    block_lookup = {r["block_id"]:r for r in block_results}
    for f in flights:
        br = block_lookup[f.block_id]
        flight_results.append({
            "flight_id":f.flight_id, "block_id":f.block_id, "origin":f.origin,
            "destination":f.destination, "departure":f.departure, "arrival":f.arrival,
            "status":"Covered" if br["covered"] else "Review required",
            "reason":br["reason"]
        })
    return {
        "blocks":block_results, "flights":flight_results,
        "scheduled_flights":total_flights, "affected_blocks":affected_blocks,
        "covered_flights":covered_flights, "exposed_flights":exposed_flights,
        "reserves_deployed":len(reserve_used),
        "deployed": [{"crew_id":c.crew_id,"role":c.role,"base":c.base} for c in deployed],
        "uncovered_blocks":uncovered_blocks
    }

@app.route("/")
def index():
    crew = Crew.query.order_by(Crew.base, Crew.role, Crew.is_reserve, Crew.crew_id).all()
    blocks = DutyBlock.query.order_by(DutyBlock.report_time).all()
    flights_count = Flight.query.count()
    latest = Scenario.query.order_by(Scenario.created_at.desc()).limit(5).all()
    active = [c for c in crew if not c.is_reserve]
    last = latest[0] if latest else None
    return render_template("index.html", crew=crew, blocks=blocks, flights_count=flights_count,
                           active=active, latest=latest, last=last)

@app.post("/simulate")
def run_simulation():
    unavailable = request.form.getlist("unavailable")
    rank = max(0, min(2, int(request.form.get("reserve_rank_limit", 1))))
    delay = max(0, min(240, int(request.form.get("delay_minutes", 30))))
    max_duty = max(6.0, min(12.0, float(request.form.get("max_duty_hours", 8))))
    min_rest = max(8.0, min(14.0, float(request.form.get("min_rest_hours", 10))))
    name = request.form.get("scenario_name","Scenario").strip()[:100] or "Scenario"
    result = simulate(unavailable, rank, delay, max_duty, min_rest)
    record = Scenario(name=name, unavailable_json=json.dumps(unavailable),
        reserve_rank_limit=rank, delay_minutes=delay, max_duty_hours=max_duty,
        min_rest_hours=min_rest, scheduled_flights=result["scheduled_flights"],
        affected_blocks=result["affected_blocks"], covered_flights=result["covered_flights"],
        exposed_flights=result["exposed_flights"], reserves_deployed=result["reserves_deployed"],
        result_json=json.dumps(result))
    db.session.add(record)
    db.session.commit()
    return redirect(url_for("scenario_detail", scenario_id=record.id))

@app.route("/scenario/<int:scenario_id>")
def scenario_detail(scenario_id):
    s = db.get_or_404(Scenario, scenario_id)
    result = json.loads(s.result_json)
    unavailable = json.loads(s.unavailable_json)
    return render_template("scenario.html", s=s, result=result, unavailable=unavailable)

@app.route("/history")
def history():
    scenarios = Scenario.query.order_by(Scenario.created_at.desc()).all()
    return render_template("history.html", scenarios=scenarios)

@app.route("/data")
def data_page():
    crew = Crew.query.order_by(Crew.base, Crew.role, Crew.crew_id).all()
    blocks = DutyBlock.query.order_by(DutyBlock.report_time).all()
    flights = Flight.query.order_by(Flight.departure).all()
    return render_template("data.html", crew=crew, blocks=blocks, flights=flights)

@app.route("/export.xlsx")
def export_excel():
    crew = pd.read_sql(db.select(Crew).order_by(Crew.base, Crew.crew_id), db.engine)
    blocks = pd.read_sql(db.select(DutyBlock).order_by(DutyBlock.block_id), db.engine)
    flights = pd.read_sql(db.select(Flight).order_by(Flight.departure), db.engine)
    scenarios = pd.read_sql(db.select(Scenario).order_by(Scenario.created_at.desc()), db.engine)
    assumptions = pd.DataFrame([
        ["Data status","Synthetic academic demonstration records"],
        ["Duty threshold","Illustrative configurable modelling assumption; not DGCA legal limit"],
        ["Rest threshold","Illustrative configurable modelling assumption; not DGCA legal limit"],
        ["Scope","Crew availability, standby eligibility, duty blocks and flight coverage only"],
        ["Not modelled","Full pairing, cumulative limits, time zones, deadheading, aircraft rotations, slots, complete FDTL"]
    ], columns=["Item","Description"])
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        crew.to_excel(writer, sheet_name="Crew", index=False)
        blocks.to_excel(writer, sheet_name="Duty Blocks", index=False)
        flights.to_excel(writer, sheet_name="Flights", index=False)
        scenarios.to_excel(writer, sheet_name="Scenario History", index=False)
        assumptions.to_excel(writer, sheet_name="Assumptions", index=False)
        for ws in writer.book.worksheets:
            ws.freeze_panes = "A2"
            ws.auto_filter.ref = ws.dimensions
            for col in ws.columns:
                max_len = max((len(str(cell.value or "")) for cell in col), default=10)
                ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 2, 12), 42)
    output.seek(0)
    return send_file(output, as_attachment=True, download_name="ROSTERGUARD_Database_Export.xlsx",
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

@app.route("/export.csv/<table_name>")
def export_csv(table_name):
    models = {"crew":Crew, "blocks":DutyBlock, "flights":Flight}
    if table_name not in models:
        abort(404)
    model = models[table_name]
    rows = db.session.execute(db.select(model)).scalars().all()
    columns = [c.name for c in model.__table__.columns]
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(columns)
    for row in rows:
        writer.writerow([getattr(row, c) for c in columns])
    return send_file(io.BytesIO(output.getvalue().encode("utf-8-sig")), as_attachment=True,
                     download_name=f"rosterguard_{table_name}.csv", mimetype="text/csv")

@app.route("/about")
def about():
    return render_template("about.html")

@app.errorhandler(500)
def internal_error(e):
    db.session.rollback()
    return render_template("error.html"), 500

with app.app_context():
    db.create_all()
    seed_database()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
