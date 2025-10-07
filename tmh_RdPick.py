# Import the necessary libraries
from flask import Flask, render_template, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from datetime import datetime

# Create Flask app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database and Marshmallow
db = SQLAlchemy(app)
ma = Marshmallow(app)

# -------------------
# Database Model
# -------------------
class ReadyToPickup(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    DATE_STAMP = db.Column(db.String(100), nullable=False)
    MISSION_ID = db.Column(db.String(100), nullable=False)
    SRC_LOC = db.Column(db.String(100), nullable=False)
    DEST_LOC = db.Column(db.String(100), nullable=False)

    def __init__(self, DATE_STAMP, MISSION_ID, SRC_LOC, DEST_LOC):
        self.DATE_STAMP = DATE_STAMP
        self.MISSION_ID = MISSION_ID
        self.SRC_LOC = SRC_LOC
        self.DEST_LOC = DEST_LOC

# -------------------
# Schema (Serializer)
# -------------------
class ReadyToPickupSchema(ma.Schema):
    class Meta:
        # Use the model attribute to tell Marshmallow which SQLAlchemy model to inspect
        model = ReadyToPickup
        # The fields attribute is still used here to specify which fields to include
        fields = ("id", "DATE_STAMP", "MISSION_ID", "SRC_LOC", "DEST_LOC")
        # Optionally, you can explicitly exclude the session for better compatibility:
        # load_instance = True


pickup_schema = ReadyToPickupSchema()
pickups_schema = ReadyToPickupSchema(many=True)

# Uncomment this once to create the database file
#with app.app_context():
#    db.create_all()

# GET all ReadyToPickup records
@app.route('/exactaApi/PickRequest', methods=['GET'])
def pick_request_get():
    pickups = ReadyToPickup.query.order_by(ReadyToPickup.id.desc()).all()
    return jsonify(pickups_schema.dump(pickups))

# GET single record by ID
@app.route('/exactaApi/PickRequest/<int:id>', methods=['GET'])
def pick_request_get_one(id):
    pickup = ReadyToPickup.query.get_or_404(id)
    return pickup_schema.jsonify(pickup)

# POST (Create new PickRequest record)
@app.route('/exactaApi/PickRequest', methods=['POST'])
def pick_request_post():
    try:
        data = request.get_json()

        DATE_STAMP = data.get('DATE_STAMP')
        MISSION_ID = data.get('MISSION_ID')
        SRC_LOC = data.get('SRC_LOC')
        DEST_LOC = data.get('DEST_LOC')

        if not all([DATE_STAMP, MISSION_ID, SRC_LOC, DEST_LOC]):
            return jsonify({"error": "Missing required fields"}), 400

        new_pickup = ReadyToPickup(DATE_STAMP, MISSION_ID, SRC_LOC, DEST_LOC)
        db.session.add(new_pickup)
        db.session.commit()

        return pickup_schema.jsonify(new_pickup), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# DELETE a record
@app.route('/exactaApi/PickRequest/<int:id>', methods=['DELETE'])
def ready_to_pickup_delete(id):
    pickup = ReadyToPickup.query.get_or_404(id)
    db.session.delete(pickup)
    db.session.commit()
    return jsonify({"message": f"Task {id} deleted successfully"})


# -------------------
# Run the Flask app
# -------------------
if __name__ == '__main__':
    app.run(host="0.0.0.0",port="5000",debug=True)
