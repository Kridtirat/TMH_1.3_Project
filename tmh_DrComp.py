import requests
import json
import time
from datetime import datetime
import sys

from CITL_LinuxPy import *

######PLC MAIN START OPERATION SECTION#######
def run_plc():

    
    lPath = []
    # Init MDR Function
    mdrAppInit()
    # Communication Channel Open
    sCommCh = 12
    lCommTimeout = 50
    sRet = mdrOpen(sCommCh, -1, lPath, lCommTimeout)
    #print("Path:",lPath[0]) # show 12
    
    if sRet != 0:
        print("mdrOpen MainRunPLC Failed {}\n".format(sRet))
        return -1
    

    while True :
        try:
            
            PLC_Read_data(sRet,lPath)
            time.sleep(10)

        except IndexError:
            print("Index Error ")
            

        except KeyboardInterrupt:
            # Close Channel
            sRet = mdrClose(lPath[0])
            if sRet != 0:
                print("mdrClose Failed {}\n".format(sRet))
                return -1
            return 0

######PLC READ PLC SECTION#######
def PLC_Read_data(sRet,lPath):


#### Read Bit :  M5001 Pick_AGV_Recev,M5100 Drop_AGV_Req 2 block #####
    Read_MDev = [2,4,5001,1,4,5100,1]
    Read_bitM = [] # Receive M 16bit in decimal data
    MBufSize = 4 # (2block x 2)
    sRet = mdrRandR(lPath[0], 4, 0, 0, 0, 0, Read_MDev, Read_bitM, MBufSize) #Command receive data from PLC
    print("Data Recieve M: = {}\n".format(Read_bitM))

    
####  READ WORD : D5065-D5067 MISSION_ID ####
    lSize_D5065 = [6] # lSize = totaldata x 2
    Read_D5065 = []
    sRet = mdrReceive(lPath[0], 4, 0, 0, 0, 0, 13, 5065, lSize_D5065, Read_D5065) #Command receive data from PLC
    print("Recieve D5065: = {}\n".format(Read_D5065))
    
####  CHECK Bit : #M5001 Pick_AGV_Recev ####    
    if Read_bitM[0] == 1 : 

        print("*M5001 AGC PickRequest Complete Sent Response to Bastain*")
        Bastain_Pick_Resp(sRet,lPath)

####  CHECK Bit : #M5100 Drop_AGV_Req  ####  
    if Read_bitM[1] == 1 : #M5100
        print("*M5100 AGC DropCompleted Sent Request to Bastain*")
        #Bastain_Drop_Resp(sRet,lPath,mission_id,mission_status)
        storage_item_code = Read_D5065
        #print(storage_item_code)
   
        item_result=[]
        for num in storage_item_code:
            data = int(num)
            w1 = data & 0x00ff
            w2 = data & 0xff00
            _w2 = w2>>8
            #print("W1 :",w1)
            #print("W2 :",_w2)
            a_data = (chr(w1))+(chr(_w2))
            #print("2 Char : ",a_data)
            item_result += a_data
            #print(item_result)
        str_item = ''.join(item_result)
        #print("Join Item code : ",str_item)
        _str_item = str_item.replace("\x00","",-1)
        #print("Old Item",_str_item) #Old Item 2110140003123100
        sprit_str_item = _str_item[:10]+','+_str_item[10:11]+','+_str_item[11:] #2110150001,2,7
        ####Sprit Item code data#####
        #print("Storage ItemCode:",_str_item)  #Storage ItemCode: 2110140003123100
        #sprit_str_item = _str_item[:10]+','+_str_item[10:13]+','+_str_item[13:] #2110140003,123,100
        #sprit_str_item = _str_item[:10]+','+_str_item[10:] #2110150001,27
        #print(sprit_str_item) #2110150001,27
        #_sprit_str_item = _str_item[10:]
        pen_item = _str_item[10:11]
        mouse_item = _str_item[11:]
        print("BASKET Pen:",pen_item, "and Mouse :",mouse_item) # 2,7
        #print("Sprit Item : ",_sprit_str_item) #Sprit Item :  27
   
    
    
    if sRet != 0: #Check when error send error code
        print("mdrReceive Failed {}\n".format(sRet))
        return -1  
        
      



##########AGC PickRequest Complete Sent Response to Bastain#############
def Bastain_Pick_Resp(mission_id):
    # Server URL
    url = "http://192.168.20.50:5000/exactaApi/PickCompleted"

    # Example payload (you can change values dynamically)
    payload = {
        "DATE_STAMP": datetime.now().strftime("%Y%m%d%H%M%S"),  # auto-generate timestamp
        "MISSION_RESPONSE" "9001"
        "MISSION_ID": mission_id,
        "MISSION_STATUS": "0"
        }
        #MISSION_RESPONSE: 9001 -> AGV Receive completed
        #MISSION_STATUS : 0 ->  MISSION_Incompleted
    # Send POST request
    try:
        response = requests.post(url, json=payload, timeout=5)

        # Check response
        if response.status_code == 200 or response.status_code == 201:
            print("✅ POST successful!")
            print("Response:", response.json())
        else:
            print(f"⚠️ Error {response.status_code}: {response.text}")

    except requests.exceptions.RequestException as e:
        print("❌ Request failed:", str(e))

##########AGC DropCompleted Sent Request to Bastain#############
def Bastain_Drop_Resp(mission_id,mission_status):
    # Server URL
    url = "http://192.168.20.50:5000/exactaApi/DropCompleted"

    # Example payload (you can change values dynamically)
    payload = {
        "DATE_STAMP": datetime.now().strftime("%Y%m%d%H%M%S"),  # auto-generate timestamp
        "MISSION_RESPONSE" "0"
        "MISSION_ID": mission_id,
        "MISSION_STATUS": mission_status
        }
        #MISSION_RESPONSE: 0 -> AGV DropCompleted/MISSION Completed
        #MISSION_STATUS :  100:MISSION_Success,101:MISSION_Failed,102:MISSION_Exception

    # Send POST request
    try:
        response = requests.post(url, json=payload, timeout=5)

        # Check response
        if response.status_code == 200 or response.status_code == 201:
            print("✅ POST successful!")
            print("Response:", response.json())
        else:
            print(f"⚠️ Error {response.status_code}: {response.text}")

    except requests.exceptions.RequestException as e:
        print("❌ Request failed:", str(e))




if __name__ == '__main__':
    run_plc()
    while True:
        
        pass