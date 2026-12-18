
from app import db
from datetime import datetime


class Scan(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=True
    )

    target_ip = db.Column(db.String(45), nullable=False)

    total_ports = db.Column(db.Integer, default=0)

    open_ports = db.Column(db.Integer, default=0)

    closed_ports = db.Column(db.Integer, default=0)

    scan_date = db.Column(db.DateTime, default=datetime.utcnow)
