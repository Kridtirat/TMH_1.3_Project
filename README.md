
# PLC Gateway REST-API with RD55UP12-V 

A simple and scalable REST API built with **Python Flask**, designed as a starting point for microservice or industrial system integration projects.

---
** How to preview markdow : ctrl + shift + v **

## Project Decription

This project have 2 side communications gateway

1st side data transfer RD55UP12-V to Bastain SCADA server it's provides RESTful endpoints to handle client-server communication using JSON.  
It can serve as a mock server with Flask and serve as a client with python requests the both inside RD55UP12-V for automation systems.

2nd side data transfer RD55UP12-V to iQ-R CPU via CITL_library to handle via base-cpu between CPU-to-CPU cummunication.
It can communicate bit signal and device data for data transferring.

---

## Feature
- RESTful API structure ('GET','POST','PUT','DELETE')
- JSON request/response format
- CORS support for web integration
- Logging and error handling included
- iQ-R CPU data transfer to RD55UP12-V to Bastain mock server

## Tech Stack
| Component | Desciption |
|-----------|------------| 
| **OS environment**| debian 11.11 |
| **RD55UP12-V Architechture**| armv71 armht 32bit | 
| **Language** | Python 3.9.2, PIP 20.3.4 |
| **Framework** | Flask  |
| **Dependencies** | `flask3.1.2`,`flask-marshmallow 1.3.0`,`flask-SQLAlchemy 3.1.1`,`marshmallow 4.0.1`,`SQLAlchemy 2.0.43`, `requests 2.32.5` |
| **Testing Tool** | Postman / curl |
| **Configuration Tool** | GXWork3



---

## ⚙️ Installation

Clone this repository and install dependencies.

```bash
# 1 Clone project
git clone https://github.com/yourname/flask-rest-api.git
cd flask-rest-api

# 2 Create virtual environment
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate

# 3 Install dependencies
pip install -r requirements.txt

# 4 Create .env file (see example below)

```
## SQLiteDB 
* /instance/pick_req
* /instance/drop_comp
* Change this "class PickRequestDBSchema(ma.SQLAlchemyAutoSchema)" for RD55UP12-V test
* Change this "class PickRequestDBSchema(ma.Schema)" for PC test
* Delete "#" for Comment of "with app.app_context(): db.create_all()" to create new database
    

## Run Server
* Bastian Server IP Address  : 192.168.20.50:5000
* RD55UP12-V IP Address      : 192.168.20.10:5050


---
## API Endpoints
| Method | Endpoint | Description |
|-----------|------------|--------|
| `GET`|/exactaApi/PickRequest | All ReadyToPickup records|
| `POST`|/exactaApi/PickRequest| Create new PickRequest records|
| `DELETE`|/exactaApi/PickRequest/id| Delete ReadyToPickup records|

---
## Example JSON Payload
> PickRequest 
* AGV <- RD55UP12-V <- Bastain Mock Server
```bash
{
    "DATE_STAMP":"20250403031020",
    "MISSION_ID":"000001",
    "SRC_LOC":"023/024",
    "DEST_LOC":"025"
}
##PLC Device and Signal list
#DATE_STAMP     :   D5000-D5009 
#MISSION_ID     :   D5010-D5012
#SRC_LOC        :   D5015-D5016
#DEST_LOC       :   D5020-D5021
#Pick_Req_Recev   :   M5000
#Pick_AGV_Recev   :   M5001 *Reset Pick_Request_Receive and Trigger PickResponse
```
> PickResponse
* AGV -> RD55UP12-V -> Bastain Mock Server
```bash
{
    "DATE_STAMP": "20250403031020",
    "MISSION_RESPONSE": "9001",
    "MISSION_ID": "000001",
    "MISSION_STATUS": "0"
}
* MISSION_RESPONSE: 9001 -> AGV Receive completed
* MISSION_STATUS : 0 ->  MISSION_Incompleted
#DATE_STAMP         :   D5050-D5059
#MISSION_RESPONSE   :   D5060-D5061
#MISSION_ID         :   D5065-D5067
#MISSION_STATUS     :   D5070-D5071
#Pick_AGV_Recev     :   M5001 *Reset Pick_Request_Receive and Trigger PickResponse
```
> Bastain Mock Server Response : 
* AGV <- RD55UP12-V <- Bastain Mock Server
```bash
{
  "status": "200",
  "message": "Bastian Receive Completed"
}
```
> DropCompleted
Request :
* AGV -> RD55UP12-V -> Bastain Mock Server
```bash
{
    "DATE_STAMP": "20250403031020",
    "MISSION_RESPONSE": 0,
    "MISSION_ID": "000001",
    "MISSION_STATUS": "0"
}
* MISSION_RESPONSE: 0 -> AGV DropCompleted/MISSION Completed
* MISSION_STATUS :  100 ->  MISSION_Success
*                   101 ->  MISSION_Failed
*                   102 ->  MISSION_Exception
#DATE_STAMP         :   D5100-D5109
#MISSION_RESPONSE   :   D5110-D5111
#MISSION_ID         :   D5115-D5117
#MISSION_STATUS     :   D5120-D5121
#Drop_AGV_Req       :   M5100
#Drop_AGV_Comp      :   M5101 *Reset Drop_AGV_Request
```
> Bastain Mock Server Response : 
* AGV <- RD55UP12-V <- Bastain Mock Server
```bash
{
  "status": "200",
  "message": "Bastian Receive Completed"
}
```

---
## Project Structure
<pre> ```text flask-rest-api/
│ 
├── app.py # Main application file 
├── requirements.txt # Dependencies 
├── .env # Environment config 
├── README.md # Documentation 
│ 
├── /templates
│   ├──client.html
│   └──
│ 
├── /instance  
│   └── drop.db
│   └── site.db ``` </pre>



## Test with Postman

## Test with Mock Server

## Author


