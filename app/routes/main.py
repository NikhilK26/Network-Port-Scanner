from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)
from app.models.user import User

from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

import csv
import io
from flask import make_response
from flask import (
    Blueprint,
    jsonify,
    request,
    render_template,
    make_response,
    redirect,
    flash
)
from app.scanner.port_scanner import scan_ports
from app import db
from app.models.scan import Scan
import ipaddress

main = Blueprint("main", __name__)

@main.route("/")
@login_required
def index():
    return render_template("index.html")

@main.route("/api/status", methods=["GET"])
def status():
    return jsonify({
        "application": "Network Port Scanner",
        "status": "Running",
        "message": "Backend API is working successfully"
    })



@main.route("/api/scan", methods=["POST"])
@login_required
def start_scan():

    data = request.get_json(silent=True)

    # Check request data
    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request. Please provide valid JSON data."
        }), 400

    target_ip = data.get("target_ip")
    start_port = data.get("start_port", 1)
    end_port = data.get("end_port", 100)

    # Check target IP
    if not isinstance(target_ip, str) or not target_ip.strip():
        return jsonify({
            "error": "Please enter a valid target IP address."
        }), 400

    target_ip = target_ip.strip()

    try:
        ipaddress.ip_address(target_ip)

        # Reject boolean values and invalid port types
        if isinstance(start_port, bool) or isinstance(end_port, bool):
            raise ValueError

        start_port = int(start_port)
        end_port = int(end_port)

        if not (1 <= start_port <= end_port <= 65535):
            raise ValueError

    except (ValueError, TypeError):
        return jsonify({
            "error": "Invalid IP address or port range."
        }), 400

    # Perform the port scan
    results = scan_ports(target_ip, start_port, end_port)

    # Calculate statistics
    open_ports = sum(
        1 for result in results
        if result["status"] == "Open"
    )

    closed_ports = sum(
        1 for result in results
        if result["status"] == "Closed"
    )

    # Save scan information in database
    try:
        new_scan = Scan(
            user_id=current_user.id,
            target_ip=target_ip,
            total_ports=len(results),
            open_ports=open_ports,
            closed_ports=closed_ports
        )

        db.session.add(new_scan)
        db.session.commit()

    except Exception:
        db.session.rollback()

        return jsonify({
            "error": "Unable to save scan results. Please try again."
        }), 500

    return jsonify({
        "message": "Scan completed successfully",
        "target_ip": target_ip,
        "total_ports": len(results),
        "open_ports": open_ports,
        "closed_ports": closed_ports,
        "results": results
    }), 200



@main.route("/api/stats", methods=["GET"])
@login_required
def get_stats():

    scans = Scan.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Scan.scan_date.desc()
    ).all()

    total_scans = len(scans)
    total_open_ports = sum(scan.open_ports for scan in scans)
    total_closed_ports = sum(scan.closed_ports for scan in scans)

    return jsonify({
        "total_scans": total_scans,
        "open_ports": total_open_ports,
        "closed_ports": total_closed_ports
    })


@main.route("/api/history", methods=["GET"])
@login_required
def scan_history():

    scans = Scan.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Scan.scan_date.desc()
    ).all()

    history = []

    for scan in scans:
        history.append({
            "id": scan.id,
            "target_ip": scan.target_ip,
            "total_ports": scan.total_ports,
            "open_ports": scan.open_ports,
            "closed_ports": scan.closed_ports,
            "scan_date": scan.scan_date.strftime(
                "%d-%m-%Y %I:%M:%S %p"
            )
        })

    return jsonify({
        "total_records": len(history),
        "history": history
    })

@main.route("/history")
@login_required
def history_page():
    return render_template("history.html")


@main.route("/api/export/csv", methods=["GET"])
@login_required
def export_csv():

    scans = Scan.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Scan.scan_date.desc()
    ).all()

    output = io.StringIO()
    writer = csv.writer(output)

    # CSV column headings
    writer.writerow([
        "Scan ID",
        "Target IP",
        "Total Ports",
        "Open Ports",
        "Closed Ports",
        "Scan Date"
    ])

    # Add scan records
    for scan in scans:
        writer.writerow([
            scan.id,
            scan.target_ip,
            scan.total_ports,
            scan.open_ports,
            scan.closed_ports,
            scan.scan_date.strftime("%d-%m-%Y %I:%M:%S %p")
        ])

    response = make_response(output.getvalue())

    response.headers["Content-Disposition"] = (
        "attachment; filename=scan_report.csv"
    )

    response.headers["Content-Type"] = "text/csv"

    return response

@main.route("/api/export/pdf", methods=["GET"])
@login_required
def export_pdf():

    scans = Scan.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Scan.scan_date.desc()
    ).all()

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4
    )

    styles = getSampleStyleSheet()
    elements = []

    elements.append(
        Paragraph("Network Port Scanner Report", styles["Title"])
    )

    elements.append(Spacer(1, 20))

    data = [[
        "Scan ID",
        "Target IP",
        "Total Ports",
        "Open",
        "Closed",
        "Scan Date"
    ]]

    for scan in scans:
        data.append([
            str(scan.id),
            scan.target_ip,
            str(scan.total_ports),
            str(scan.open_ports),
            str(scan.closed_ports),
            scan.scan_date.strftime("%d-%m-%Y")
        ])

    table = Table(data, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(table)

    document.build(elements)

    buffer.seek(0)

    response = make_response(buffer.getvalue())

    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = (
        "attachment; filename=scan_report.pdf"
    )

    return response




@main.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        # Check empty fields
        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return redirect("/register")

        # Validate username
        if len(username) < 3:
            flash("Username must contain at least 3 characters.", "danger")
            return redirect("/register")

        # Validate email
        if "@" not in email or "." not in email.split("@")[-1]:
            flash("Please enter a valid email address.", "danger")
            return redirect("/register")

        # Validate password length
        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
            return redirect("/register")

        # Check duplicate username
        if User.query.filter_by(username=username).first():
            flash("Username already exists.", "danger")
            return redirect("/register")

        # Check duplicate email
        if User.query.filter_by(email=email).first():
            flash("Email already registered.", "danger")
            return redirect("/register")

        # Create new user
        user = User(
            username=username,
            email=email
        )

        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        login_user(user)

        return redirect("/")

    return render_template("register.html")



@main.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Please enter both username and password.", "danger")
            return redirect("/login")

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            return redirect("/")

        flash("Invalid username or password.", "danger")
        return redirect("/login")

    return render_template("login.html")



@main.route("/logout")
@login_required
def logout():

    logout_user()

    return redirect("/login")



@main.route("/api/delete-scan/<int:scan_id>", methods=["DELETE"])
@login_required
def delete_scan(scan_id):

    scan = Scan.query.filter_by(
        id=scan_id,
        user_id=current_user.id
    ).first()

    if scan is None:
        return jsonify({
            "success": False,
            "message": "Scan not found or access denied."
        }), 404

    db.session.delete(scan)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Scan deleted successfully."
    })

@main.route("/settings")
@login_required
def settings():
    return render_template("settings.html")
