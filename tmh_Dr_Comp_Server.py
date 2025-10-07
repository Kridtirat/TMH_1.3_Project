from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///drop.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
ma = Marshmallow(app)

# -------------------
# Database Models
# -------------------
class ReadyToPickup(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    DATE_STAMP = db.Column(db.String(100), nullable=False)
    MISSION_ID = db.Column(db.String(100), nullable=False)
    SRC_LOC = db.Column(db.String(100), nullable=False)
    DEST_LOC = db.Column(db.String(100), nullable=False)

class DropCompleted(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    DATE_STAMP = db.Column(db.String(100), nullable=False)
    MISSION_ID = db.Column(db.String(100), nullable=False)
    MISSION_STATUS = db.Column(db.String(50), nullable=False)

# -------------------
# Schemas
# -------------------
class ReadyToPickupSchema(ma.Schema):
    class Meta:
        fields = ("id", "DATE_STAMP", "MISSION_ID", "SRC_LOC", "DEST_LOC")

class DropCompletedSchema(ma.Schema):
    class Meta:
        fields = ("id", "DATE_STAMP", "MISSION_ID", "MISSION_STATUS")

ready_schema = ReadyToPickupSchema()
ready_schemas = ReadyToPickupSchema(many=True)

drop_schema = DropCompletedSchema()
drop_schemas = DropCompletedSchema(many=True)

# -------------------
# Initialize DB
# -------------------
with app.app_context():
    db.create_all()

# -------------------
# Routes
# -------------------

@app.route('/')
def index():
    return jsonify({"message": "Flask API running"})

# ReadyToPickup POST
@app.route('/exactaApi/PickRequest', methods=['POST'])
def ready_to_pickup_post():
    try:
        data = request.get_json()
        new_pickup = ReadyToPickup(
            DATE_STAMP=data["DATE_STAMP"],
            MISSION_ID=data["MISSION_ID"],
            SRC_LOC=data["SRC_LOC"],
            DEST_LOC=data["DEST_LOC"]
        )
        db.session.add(new_pickup)
        db.session.commit()
        return ready_schema.jsonify(new_pickup), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# ✅ New DropCompleted POST API
@app.route('/exactaApi/DropCompleted', methods=['POST'])
def drop_completed_post():
    try:
        data = request.get_json()
        new_drop = DropCompleted(
            DATE_STAMP=data["DATE_STAMP"],
            MISSION_ID=data["MISSION_ID"],
            MISSION_STATUS=data["MISSION_STATUS"]
        )
        db.session.add(new_drop)
        db.session.commit()
        return drop_schema.jsonify(new_drop), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# GET all DropCompleted
@app.route('/exactaApi/DropCompleted', methods=['GET'])
def drop_completed_get():
    drops = DropCompleted.query.all()
    return jsonify(drop_schemas.dump(drops))

# -------------------
# Run server
# -------------------
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
