from opcua import ua, Server
from opcua.server.history_sql import HistorySQLite
import time
import random
from datetime import datetime

server = Server()
server.set_endpoint("opc.tcp://100.71.134.20:4840")
server.set_server_name("Historical Demo Server")

uri = "urn:lab:historical-demo"
idx = server.register_namespace(uri)

objects = server.get_objects_node()
ctrl = objects.add_object(idx, "Controller")

pv_t = ctrl.add_variable(idx, "PV_T_C", 20.0)      
pv_p = ctrl.add_variable(idx, "PV_P_bar", 1.0)    
sp_t = ctrl.add_variable(idx, "SP_T_C", 20.0)     

access_mask = ua.AccessLevel.CurrentRead | ua.AccessLevel.HistoryRead

for var in (pv_t, pv_p, sp_t):
    var.set_attribute(ua.AttributeIds.AccessLevel, ua.DataValue(access_mask))
    var.set_attribute(ua.AttributeIds.Historizing, ua.DataValue(True))


history = HistorySQLite("history.db")  
server.iserver.history_manager.set_storage(history)

server.start()
print("opc.tcp://100.71.134.20:4840:4840")


hist_fn = getattr(server, "historize_node_data_change",
                  getattr(server, "historize_data_change", None))


hist_fn(pv_t, period=None, count=0)
hist_fn(pv_p, period=None, count=0)
hist_fn(sp_t, period=None, count=0)   


setpoint = 20.0
direction = 1          
step = 0.02           

try:
    while True:

        t = 20.0 + random.uniform(-0.5, 0.5)
        
        p = 1.0 + random.uniform(-0.05, 0.05)

        setpoint += step * direction
        if setpoint >= 25.0:
            setpoint = 25.0
            direction = -1
        elif setpoint <= 18.0:
            setpoint = 18.0
            direction = 1

        pv_t.set_value(ua.Variant(t, ua.VariantType.Double))
        pv_p.set_value(ua.Variant(p, ua.VariantType.Double))
        sp_t.set_value(ua.Variant(setpoint, ua.VariantType.Double))

        time.sleep(1.0)

except KeyboardInterrupt:
    pass
finally:
    server.stop()
    print("Сервер остановлен")