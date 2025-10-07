# Import the necessary libraries
from flask import Flask, render_template, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_marshmallow import Marshmallow
from datetime import datetime
import requests
import json
from datetime import datetime

#from CITL_LinuxPy import *

# Create Flask app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pick_req.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database and Marshmallow
db = SQLAlchemy(app)
ma = Marshmallow(app)

# -------------------
# Database Model
# -------------------
class PickRequestDB(db.Model):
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
class PickRequestDBSchema(ma.Schema):
    class Meta:
        # Use the model attribute to tell Marshmallow which SQLAlchemy model to inspect
        model = PickRequestDB
        # The fields attribute is still used here to specify which fields to include
        fields = ("id", "DATE_STAMP", "MISSION_ID", "SRC_LOC", "DEST_LOC")
        # Optionally, you can explicitly exclude the session for better compatibility:
        # load_instance = True


pick_req_schema = PickRequestDBSchema()
picks_req_schema = PickRequestDBSchema(many=True)

# Uncomment this once to create the database file
#with app.app_context():
#    db.create_all()


######################################################
#################API DATA SECTION#####################
#----------------READY TO PICKUP----------------------
######################################################

# GET all PickRequestDB records
@app.route('/exactaApi/PickRequest', methods=['GET'])
def pick_request_get():
    pickups = PickRequestDB.query.order_by(PickRequestDB.id.desc()).all()
    return jsonify(picks_req_schema.dump(pickups))

# POST (create new record)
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

        #print(DATE_STAMP,MISSION_ID,SRC_LOC,DEST_LOC)
        new_pickup = PickRequestDB(DATE_STAMP, MISSION_ID, SRC_LOC, DEST_LOC)
        db.session.add(new_pickup)
        db.session.commit()

        #TEST FOR BASKET NO GET
        _count = PickRequestDB.query.count()
        item = _count-1
        Pickup_all = PickRequestDB.query.all()

        #print(item)
        #print(Pickup_all)

        date_stamp=[]
        mission_id=[]
        src_loc=[]
        dest_loc=[]

        for Pickups in Pickup_all:

            date_stamp.append(Pickups.DATE_STAMP)
            mission_id.append(Pickups.MISSION_ID)
            src_loc.append(Pickups.SRC_LOC)
            dest_loc.append(Pickups.DEST_LOC)
            
        #print(mission_id)
        DST_1 = convert_datetime(date_stamp,item)
        MSID_1 = convert_mission_id(mission_id,item)
        SRC_LOC_1 = convert_src_loc(src_loc,item)
        DEST_LOC_1 = convert_dest_loc(dest_loc,item)
        #print(MSID_1)
    
        print(" BEFORE PICK REQUEST RECEIVE FROM BASTAIN TO PLC")
        print(DST_1) 
        print(MSID_1)
        print(SRC_LOC_1)
        print(DEST_LOC_1)
        plc_pick_request(DST_1,MSID_1,SRC_LOC_1,DEST_LOC_1)
        
        return pick_req_schema.jsonify(new_pickup), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

##################################################
#################CONVERT DATA SECTION#############
##################################################

def convert_datetime(date_data,item): #14digit
    #CONVERT DATE TIME
    date_time = date_data[item]
    _date_time = date_time[:2]+','+date_time[2:4]+','+date_time[4:6]+','+date_time[6:8]+','+date_time[8:10]+','+date_time[10:12]+','+date_time[12:]
    #print(_date_time) #2021,09,29,12,55,19
    _date_time1 = _date_time.split(",") #['00', '00', '00', '09'] 
    Date_time=[]
    for _it in _date_time1:
        if _it == "":
            # _it=null
            _it= 0
        else:
            _it1 = _it[:1]
            _it2 = _it[1:]
            #print(_it1)
            #print(_it2)
            if _it1 == "":
                _its1= 0
            else:
                _its1 = (ord(_it1))
            if _it2 == "":
                _its2= 0
            else:
                _its2 = (ord(_it2))
            its22 = _its2<<8
            its33 = _its1 | its22
            Date_time.append(its33)

    return Date_time

def convert_mission_id(stock_item,item): #6digit
    #CONVERT MISSION ID
    stock_qty = stock_item[item]
    _stock_qty = stock_qty[:2]+','+stock_qty[2:4]+','+stock_qty[4:6]
    #print(_stock_qty)
    _stock_qty1 = _stock_qty.split(",") 
    #print(_stock_qty1) #['33', '00', '12']
    Stock_qty=[]
    for _dt in _stock_qty1:
        _dt1 = _dt[:1]
        _dt2 = _dt[1:]
        if _dt1 == "":
            _dts1= 0
        else:
            _dts1 = (ord(_dt1))
        if _dt2 == "":
            _dts2 = 0
        else:
            _dts2 = (ord(_dt2))

        dts22 = _dts2<<8
        dts33 = _dts1 | dts22
        Stock_qty.append(dts33)
    print(Stock_qty)
    return Stock_qty

def convert_src_loc(pick_item,item): #4digit
    #CONVERT REMAIN QTY
    pick_qty = pick_item[item]
    _pick_qty = pick_qty[:2]+','+pick_qty[2:4] #5
    _pick_qty1 = _pick_qty.split(",")#['00']
    Picking_qty=[]
    for _dt in _pick_qty1:
        _dt1 = _dt[:1]
        _dt2 = _dt[1:]
        if _dt1 == "":
            _dts1= 0
        else:
            _dts1 = (ord(_dt1))
        if _dt2 == "":
            _dts2= 0
        else:
            _dts2 = (ord(_dt2))
        dts22 = _dts2<<8
        dts33 = _dts1 | dts22
        Picking_qty.append(dts33)
    return Picking_qty

def convert_dest_loc(worktype_item,item): #1digit
    #CONVERT REMAIN QTY
    work_type = worktype_item[item]
    _work_type = work_type[:2]+','+work_type[2:4]  #00
    _work_type1 = _work_type.split(",") #['00']
    Work_type=[]
    for _dt in _work_type1:
        _dt1 = _dt[:1]
        _dt2 = _dt[1:]
        
        if _dt1 == "":
            _dts1= 0
        else:
            _dts1 = (ord(_dt1))

        if _dt2 == "":
            _dts2= 0
        else:
            _dts2 = (ord(_dt2))

        dts22 = _dts2<<8
        dts33 = _dts1 | dts22
        Work_type.append(dts33)
    
    return Work_type

######SEND DATA TO PLC SECTION#######
#BASKET ARRIVAL REPORT
def plc_pick_request(Date_Stamp_1,Mission_ID_1,SRC_LOC_1,DEST_LOC_1):
    print("AFTER PICK REQUEST RECEIVE FROM BASTAIN TO PLC")
    lPath = []
    # Init MDR Function
    mdrAppInit()
    # Communication Channel Open
    sCommCh = 12
    lCommTimeout = 100
    sRet = mdrOpen(sCommCh, -1, lPath, lCommTimeout)
    if sRet != 0:
        print("mdrOpen PickRequest Failed {}\n".format(sRet))
        return -1

    print("D5000-D5009  DATE_STAMP:",Date_Stamp_1)
    print("D5010-D5012 MISSION_ID:",Mission_ID_1)
    print("D5015-D5016:SRC_LOC",SRC_LOC_1)
    print("D5020-D5021 DEST_LOC:",DEST_LOC_1)

    # Write Data to D5000-D5009  DATE_STAMP
    Size_D5000 = [7] #14digit 7Word
    sData_D5000 = Date_Stamp_1
    sRet_D5000 = mdrSend(lPath[0], 4, 0, 0, 0, 0, 13, 5000, Size_D5000, sData_D5000)
    if sRet_D5000 != 0:
        print("mdrSend Failed D5000 {}\n".format(sRet_D5000))
        return -1
    # Write Data to D5010-D5012 MISSION_ID
    Size_D5010 = [3] #6digit 3Word
    sData_D5010 = Mission_ID_1
    sRet_D5010 = mdrSend(lPath[0], 4, 0, 0, 0, 0, 13, 5010, Size_D5010, sData_D5010)
    if sRet_D5010 != 0:
        print("mdrSend Failed D5010 {}\n".format(sRet_D5010))
        return -1
    # Write Data to D5015-D5016:SRC_LOC
    Size_D5015 = [2] #4digit 2Word
    sData_D5015 = SRC_LOC_1
    sRet_D5015 = mdrSend(lPath[0], 4, 0, 0, 0, 0, 13, 5015, Size_D5015, sData_D5015)
    if sRet_D5015 != 0:
        print("mdrSend Failed D8126 {}\n".format(sRet_D5015))
        return -1
    # Write Data to D5020-D5021 DEST_LOC
    Size_D5020 = [2] #4digit 2Word
    sData_D5020 = DEST_LOC_1
    sRet_D5020 = mdrSend(lPath[0], 4, 0, 0, 0, 0, 13, 5020, Size_D5020, sData_D5020)
    if sRet_D5020 != 0:
        print("mdrSend Failed D8128 {}\n".format(sRet_D5020))
        return -1
        
    #if Worktype_1 == [48]:
    print("Pick_Req_Recev SEND M5000 TO PLC")
    PLC_Write_M5000(sRet,lPath) #On 1 Receive flag***
   
    # Close Channel
    sRet = mdrClose(lPath[0])
    if sRet != 0:
        print("mdrClose Failed {}\n".format(sRet))
        return -1
    return 0
    
def PLC_Write_M5000(sRet,lPath):
    plDev = [1,4,5000,1]
    psBuf = [1] # Send M 16bit in decimal data
    lBufSize = 2 # (2block x 2)
    sRet = mdrRandW(lPath[0], 4, 0, 0, 0, 0, plDev, psBuf, lBufSize) #Command Send data from PLC
    if sRet != 0: #Check when error send error code
        print("Send Failed {}\n".format(sRet))
        return -1

######################################################################
############### RESPONSE data to Bastain Server#######################
######################################################################




if __name__ == '__main__':
    
    app.run(host="0.0.0.0",port="5000",debug=True)
    