import os

# Bellone-only configuration. Fill placeholders with environment variables on Monday.
client_id = 15
location_id = 7
zone_id = 11
zone_name = ''
controller_port = int(os.getenv('BELLONE_CONTROLLER_PORT', '851'))
plc_val_prefix = '.'

mqtt_broker_details = {
    'server_url': os.getenv('BELLONE_MQTT_SERVER', ''),
    'port': int(os.getenv('BELLONE_MQTT_PORT', '8883')),
    'user': os.getenv('BELLONE_MQTT_USER', ''),
    'pass': os.getenv('BELLONE_MQTT_PASSWORD', ''),
    'use_tls': os.getenv('BELLONE_MQTT_USE_TLS', 'true').lower() == 'true',
}

email_details = {
    'url': os.getenv('BELLONE_EMAIL_URL', ''),
    'username': os.getenv('BELLONE_EMAIL_USERNAME', ''),
    'password': os.getenv('BELLONE_EMAIL_PASSWORD', ''),
}

cloud_db = {
    'host': os.getenv('BELLONE_CLOUD_DB_HOST', ''),
    'port': int(os.getenv('BELLONE_CLOUD_DB_PORT', '3306')),
    'user': os.getenv('BELLONE_CLOUD_DB_USER', ''),
    'password': os.getenv('BELLONE_CLOUD_DB_PASSWORD', ''),
    'database': os.getenv('BELLONE_CLOUD_DB_NAME', 'bellona_db'),
    'connection_timeout': 10,
}

local_db = {
    'host': os.getenv('BELLONE_LOCAL_DB_HOST', 'localhost'),
    'port': int(os.getenv('BELLONE_LOCAL_DB_PORT', '3306')),
    'user': os.getenv('BELLONE_LOCAL_DB_USER', ''),
    'password': os.getenv('BELLONE_LOCAL_DB_PASSWORD', ''),
    'database': os.getenv('BELLONE_LOCAL_DB_NAME', 'local_bellona_db'),
    'connection_timeout': 10,
}

cloud_table = 'bellona_water_pumps'
local_table = 'local_bellona_water_pumps'
diesel_cloud_table = 'bellona_DieselPump_storage'
diesel_local_table = 'local_bellona_DieselPump_storage'
alerts_table = 'bellona_alerts'
blu_ticket_table = 'bellona_blu_app_ticket_record'

sendMqttData = True


parameter_list = [
    {
        "device_type" : "pumps",
        "mqtt_topic" : "bellonapumps",
        "table" : "bellona_water_pumps",
        "frequency" : 3600,
        "counter" : 0,
        "controllers" : [
            {
                "controller_name": "LIFT-AND-OVERHEAD-TANK-CX",
                "controller_net_id": '5.103.234.244.1.1',
                "dbWrite" : True,
                "controllerObj": None,
                "items":[
                    {
                        "id" : "overheadDomestic",
                        "name" : "Overhead Domestic Tank",
                        "parameters" : [
                            {
                                "PLCVariableName" : "overheadDomesticTankLevelTotalCapacity",
                                "PLCVariableDataType" : "DINT",
                                "MQTTVariableName" : "overheadDomesticTankLevelTotalCapacity",
                                "dbWrite":True,
                            },
                            {
                                "PLCVariableName" : "overheadDomesticTankLevelPercentage",
                                "PLCVariableDataType" : "INT",
                                "MQTTVariableName" : "overheadDomesticTankLevelPercentage",
                                "columnName" : "tank_level_percentage",
                                "dbWrite":True,
                            },
                            {
                                "PLCVariableName" : "overheadDomesticTankLiters",
                                "PLCVariableDataType" : "DINT",
                                "MQTTVariableName" : "overheadDomesticTankLiters",
                                "columnName" : "tank_level_litres",
                                "dbWrite":True,
                            },
                            {
                                "PLCVariableName" : "overheadDomesticTankTrend",
                                "PLCVariableDataType" : "INT",
                                "MQTTVariableName" : "overheadDomesticTankTrend",
                                "dbWrite":True,
                                
                            }
                        ]
                    },
                    {
                        "id" : "overheadFlushTank",
                        "name" : "Overhead Flush Water Tank",
                        "parameters" : [
                            {
                                "PLCVariableName" : "overheadFlushTankLevelTotalCapacity",
                                "PLCVariableDataType" : "DINT",
                                "MQTTVariableName" : "overheadFlushTankLevelTotalCapacity",
                                "dbWrite":True,
                            },
                            {
                                "PLCVariableName" : "overheadFlushTankLevelPercentage",
                                "PLCVariableDataType" : "INT",
                                "MQTTVariableName" : "overheadFlushTankLevelPercentage",
                                "columnName" : "tank_level_percentage",
                                "dbWrite":True,
                            },
                            {
                                "PLCVariableName" : "overheadFlushTankLiters",
                                "PLCVariableDataType" : "DINT",
                                "MQTTVariableName" : "overheadFlushTankLiters",
                                "columnName" : "tank_level_litres",
                                "dbWrite":True,
                            },
                            {
                                "PLCVariableName" : "overheadFlushTankTrend",
                                "PLCVariableDataType" : "INT",
                                "MQTTVariableName" : "overheadFlushTankTrend",
                                "dbWrite":True,
                                
                            },
                        ]
                    },
                    ]
                    },
            {
                "controller_name": "FIRE-FIGHTING-PUMPS-SYSTEM-CX",
                "controller_net_id": '5.132.94.203.1.1',
                "dbWrite" : True,
                "controllerObj": None,
                "items":[
                    
                    {
                        "id" : "underGroundFlushTank",
                        "name" : "Underground Flush Tank",
                        "parameters" : [
                            {
                                "PLCVariableName" : "underGroundFlushTankLevelTotalCapacity",
                                "PLCVariableDataType" : "DINT",
                                "MQTTVariableName" : "underGroundFlushTankLevelTotalCapacity",
                                "dbWrite":True,
                            },
                            {
                                "PLCVariableName" : "underGroundFlushTankLevelPercentage",
                                "PLCVariableDataType" : "INT",
                                "MQTTVariableName" : "underGroundFlushTankLevelPercentage",
                                "columnName" : "tank_level_percentage",
                                "dbWrite":True,
                            },
                            {
                                "PLCVariableName" : "underGroundFlushTankLiters",
                                "PLCVariableDataType" : "DINT",
                                "MQTTVariableName" : "underGroundFlushTankLiters",
                                "columnName" : "tank_level_litres",
                                "dbWrite":True,
                            },
                            {
                                "PLCVariableName" : "underGroundFlushTankTrend",
                                "PLCVariableDataType" : "INT",
                                "MQTTVariableName" : "underGroundFlushTankTrend",
                                "dbWrite":True,
                                
                            }

                        ]
                    },
                 

                    {
                        "id" : "underGroundDomestic",
                        "name" : "Underground Domestic Tank",
                        "parameters" : [
                            {
                                "PLCVariableName" : "underGroundDomesticTankLevelTotalCapacity",
                                "PLCVariableDataType" : "DINT",
                                "MQTTVariableName" : "underGroundDomesticTankLevelTotalCapacity",
                                "dbWrite":True,
                            },
                            {
                                "PLCVariableName" : "underGroundDomesticTankLevelPercentage",
                                "PLCVariableDataType" : "INT",
                                "MQTTVariableName" : "underGroundDomesticTankLevelPercentage",
                                "columnName" : "tank_level_percentage",
                                "dbWrite":True,
                            },
                            {
                                "PLCVariableName" : "underGroundDomesticTankLiters",
                                "PLCVariableDataType" : "DINT",
                                "MQTTVariableName" : "underGroundDomesticTankLiters",
                                "columnName" : "tank_level_litres",
                                "dbWrite":True,
                            },
                            {
                                "PLCVariableName" : "underGroundDomesticTankTrend",
                                "PLCVariableDataType" : "INT",
                                "MQTTVariableName" : "underGroundDomesticTankTrend",
                                "dbWrite":True,
                              
                            }
                        ]
                    },
                    ]},
            {
                "controller_name": "WATER-TANK-LEVEL-AND-PUMPS-SYSTEM-CX",
                "controller_net_id": '5.140.131.40.1.1',
                "dbWrite" : True,
                "controllerObj": None,
                "items" : [
                    
                    {
                        "id" : "domesticPump1",
                        "name" : "Domestic Pump 1",
                        "parameters" : [
                            {
                                "PLCVariableName" : "domesticPump1RunStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "RunStatus",
                                "columnName" : "run_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":20
                            },
                            {
                                "PLCVariableName" : "domesticPump1TripStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "TripStatus",
                                "columnName" : "trip_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":21
                            },
                            {
                                "PLCVariableName" : "domesticPump1DpStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "DPStatus",
                                "columnName" : "DP_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            {
                                "PLCVariableName" : "domesticPump1ActualStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "ActualStatus",
                                "columnName" : "actual_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                           
                            {
                                "PLCVariableName" : "overheadDomesticTankDataError",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "data_error",
                                "columnName" : "data_error",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            
                            {
                                "PLCVariableName" : "overheadDomesticTankCommunicationError",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "communication_error",
                                "columnName" : "communication_error",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                        ]
   
                    },
                    {
                        "id" : "domesticPump2",
                        "name" : "Domestic Pump 2",
                        "parameters" : [
                            {
                                "PLCVariableName" : "domesticPump2RunStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "RunStatus",
                                "columnName" : "run_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":20
                            },
                            {
                                "PLCVariableName" : "domesticPump2TripStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "TripStatus",
                                "columnName" : "trip_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":21
                            },
                                                        {
                                "PLCVariableName" : "domesticPump2DpStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "DPStatus",
                                "columnName" : "DP_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            {
                                "PLCVariableName" : "domesticPump2ActualStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "ActualStatus",
                                "columnName" : "actual_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                              {
                                "PLCVariableName" : "underGroundDomesticTankDataError",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "data_error",
                                "columnName" : "data_error",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            
                            {
                                "PLCVariableName" : "underGroundDomesticTankCommunicationError",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "communication_error",
                                "columnName" : "communication_error",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                        ]
   
                    },
                    {
                        "id" : "flushingPump1",
                        "name" : "Flushing Pump 1",
                        "parameters" : [
                            {
                                "PLCVariableName" : "flushingPump1RunStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "RunStatus",
                                "columnName" : "run_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":20
                            },
                            {
                                "PLCVariableName" : "flushingPump1TripStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "TripStatus",
                                "columnName" : "trip_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":21
                            },
                            {
                                "PLCVariableName" : "flushingPump1DpStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "DPStatus",
                                "columnName" : "DP_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            {
                                "PLCVariableName" : "flushingPump1ActualStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "ActualStatus",
                                "columnName" : "actual_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                        
                                 {
                                "PLCVariableName" : "underGroundFlushTankDataError",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "data_error",
                                "columnName" : "data_error",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            
                            {
                                "PLCVariableName" : "underGroundFlushTankCommunicationError",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "communication_error",
                                "columnName" : "communication_error",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                        ]
   
                    },
                    {
                        "id" : "flushingPump2",
                        "name" : "Flushing Pump 2",
                        "parameters" : [
                            {
                                "PLCVariableName" : "flushingPump2RunStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "RunStatus",
                                "columnName" : "run_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":20
                            },
                            {
                                "PLCVariableName" : "flushingPump2TripStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "TripStatus",
                                "columnName" : "trip_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":21
                            },
                                                        {
                                "PLCVariableName" : "flushingPump2DpStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "DPStatus",
                                "columnName" : "DP_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            {
                                "PLCVariableName" : "flushingPump2ActualStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "ActualStatus",
                                "columnName" : "actual_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                                  {
                                "PLCVariableName" : "overheadFlushTankDataError",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "data_error",
                                "columnName" : "data_error",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            
                            {
                                "PLCVariableName" : "overheadFlushTankCommunicationError",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "communication_error",
                                "columnName" : "communication_error",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },

                        ]
   
                    },
                    {
                        "id" : "DcbPump",
                        "name" : "Dcb Pump",
                        "parameters" : [
                            {
                                "PLCVariableName" : "DcbPumpRunStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "RunStatus",
                                "columnName" : "run_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":20
                            },
                            {
                                "PLCVariableName" : "DcbPumpTripStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "TripStatus",
                                "columnName" : "trip_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":21
                            },
                                                        {
                                "PLCVariableName" : "DcbPumpDpStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "DPStatus",
                                "columnName" : "DP_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            {
                                "PLCVariableName" : "DcbPumpActualStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "ActualStatus",
                                "columnName" : "actual_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },                            
                        ]
   
                    },
                   
                ]
            },#end 1st controller
            {
                "controller_name": "FIRE-FIGHTING-PUMPSSYSTEM-CX",
                "controller_net_id": '5.132.94.203.1.1',
                "dbWrite" : True,
                "controllerObj": None,
                "items" : [
                    {
                        "id" : "sprinklerJockeyPump",
                        "name" : "Sprinkler Jockey Pump",
                        "parameters" : [
                            {
                                "PLCVariableName" : "sprinklerJockeyPumpRunStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "RunStatus",
                                "columnName" : "run_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":20
                            },
                            {
                                "PLCVariableName" : "sprinklerJockeyPumpTripStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "TripStatus",
                                "columnName" : "trip_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":21
                            },
                            {
                                "PLCVariableName" : "sprinklerJockeyPumpDpStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "DPStatus",
                                "columnName" : "DP_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            {
                                "PLCVariableName" : "sprinklerJockeyPumpActualStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "ActualStatus",
                                "columnName" : "actual_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                        ]
   
                    },
                    {
                        "id" : "sprinklerMainPump",
                        "name" : "Sprinkler Main Pump",
                        "parameters" : [
                            {
                                "PLCVariableName" : "sprinklerMainPumpRunStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "RunStatus",
                                "columnName" : "run_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":20
                            },
                            {
                                "PLCVariableName" : "sprinklerMainPumpTripStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "TripStatus",
                                "columnName" : "trip_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":21
                            },
                            {
                                "PLCVariableName" : "sprinklerMainPumpDpStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "DPStatus",
                                "columnName" : "DP_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            {
                                "PLCVariableName" : "sprinklerMainPumpActualStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "ActualStatus",
                                "columnName" : "actual_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                        ]
   
                    },
                    {
                        "id" : "boosterPump1",
                        "name" : "Booster Pump 1",
                        "parameters" : [
                            {
                                "PLCVariableName" : "boosterPump1RunStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "RunStatus",
                                "columnName" : "run_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":20
                            },
                            {
                                "PLCVariableName" : "boosterPump1TripStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "TripStatus",
                                "columnName" : "trip_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":21
                            },
                            {
                                "PLCVariableName" : "boosterPump1DpStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "DPStatus",
                                "columnName" : "DP_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            {
                                "PLCVariableName" : "boosterPump1ActualStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "ActualStatus",
                                "columnName" : "actual_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                        ]
   
                    },
                    {
                        "id" : "boosterPump2",
                        "name" : "Booster Pump 2",
                        "parameters" : [
                            {
                                "PLCVariableName" : "boosterPump2RunStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "RunStatus",
                                "columnName" : "run_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":20
                            },
                            {
                                "PLCVariableName" : "boosterPump2TripStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "TripStatus",
                                "columnName" : "trip_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":21
                            },
                            {
                                "PLCVariableName" : "boosterPump2DpStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "DPStatus",
                                "columnName" : "DP_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            {
                                "PLCVariableName" : "boosterPump2ActualStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "ActualStatus",
                                "columnName" : "actual_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                        ]
                        
   
                    },
                    {
                        "id" : "hydrantJockeyPump",
                        "name" : "Hydrant Jockey Pump",
                        "parameters" : [
                            {
                                "PLCVariableName" : "hydrantJockeyPumpRunStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "RunStatus",
                                "columnName" : "run_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":20
                            },
                            {
                                "PLCVariableName" : "hydrantJockeyPumpTripStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "TripStatus",
                                "columnName" : "trip_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":21
                            },
                                                        {
                                "PLCVariableName" : "hydrantJockeyPumpDpStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "DPStatus",
                                "columnName" : "DP_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            {
                                "PLCVariableName" : "hydrantJockeyPumpActualStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "ActualStatus",
                                "columnName" : "actual_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                        ]
   
                    },
                    {
                        "id" : "hydrantMainPump",
                        "name" : "Hydrant Main Pump",
                        "parameters" : [
                            {
                                "PLCVariableName" : "hydrantMainPumpRunStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "RunStatus",
                                "columnName" : "run_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":20
                            },
                            {
                                "PLCVariableName" : "hydrantMainPumpTripStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "TripStatus",
                                "columnName" : "trip_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":21
                            },
                            {
                                "PLCVariableName" : "hydrantMainPumpDpStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "DPStatus",
                                "columnName" : "DP_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            {
                                "PLCVariableName" : "hydrantMainPumpActualStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "ActualStatus",
                                "columnName" : "actual_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                        ]
   
                    },  
                    {
                        "id" : "dieselPump",
                        "name" : "Diesel Pump",
                        "parameters" : [
                            {
                                "PLCVariableName" : "dieselPumpRunStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "RunStatus",
                                "columnName" : "run_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":20
                            },
                            {
                                "PLCVariableName" : "dieselPumpTripStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "TripStatus",
                                "columnName" : "trip_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,
                                #"default_value":21
                            },
                                                        {
                                "PLCVariableName" : "dieselPumpDpStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "DPStatus",
                                "columnName" : "DP_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                            {
                                "PLCVariableName" : "dieselPumpActualStatus",
                                "PLCVariableDataType" : "BOOL",
                                "MQTTVariableName" : "ActualStatus",
                                "columnName" : "actual_status",
                                #"columnName": "sensor_value",
                                "lastValue" : None,
                                "dbWrite":True,   
                            },
                        ]
   
                    },                                     
                ]
            },
            {
                "controller_name": "DIESEL-PUMP-FUEL-LEVEL-CX",
                "controller_net_id": '5.103.234.128.1.1',
                "dbWrite": True,
                "controllerObj": None,
                "items": [
                    {
                        "id": "dieselPumpFuel",
                        "name": "Diesel Pump Fuel Level",
                        "parameters": [
                            {
                                "PLCVariableName": "fuelLevel",
                                "PLCVariableDataType": "REAL",
                                "MQTTVariableName": "fuelLevel",
                                "columnName": "fuelLevel",
                                "lastValue": None,
                                "dbWrite": True,
                            }
                        ]
                    }
                ]
            }
                    # Controller 2 
           
        ]
    }
        ]


