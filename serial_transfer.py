import serial
import time
import struct
import threading
from conversions import CONVERSIONS
from app_config import (
    SERIAL_BAUDRATE,
    SERIAL_WINDOWS_PORT,
    SERIAL_LINUX_PORT,
    SERIAL_INIT_SLEEP_SEC,
    SERIAL_DEINIT_SLEEP_SEC,
    SERIAL_TICK_SLEEP_SEC,
)
import platform 
   

"""
current_balloon_pressure = float(0.0)
current_clamp_pressure   = float(0.1)
right_clamp_state        = bool(False)  # set=1;  off=0;
left_clamp_state         = bool(True)  # set=1;  off=0;
mitutoyo_val             = bytearray(b"1234567890123")
mitutoyo_button          = bool(False)
diameter_val             = float(0.2)
diameter_button          = bool(True)   
k=0
"""
        


class COM_DATA:
    """Pico to computer"""
    current_balloon_pressure = float(0.0)
    current_clamp_pressure   = float(0.1)
    right_chuck_state        = bool(False)  # set=1;  off=0;
    left_chuck_state         = bool(False)  # set=1;  off=0;
    mitutoyo_val             = bytearray(b"1234567890123")
    right_clamp_state         = bool(False)
    diameter_val             = float(0.2)
    left_clamp_state         = bool(False)
    get_data                 = bool(False)  
    version                  = bytearray(b"----------")
    """Computer to pico"""
    
    enable_balloon_tracking = int(0)  # 1 enable balloon pressure tracking
    target_balloon_pressure = float(0.0)   # 0 - max pressure in psi (150)
        
    enable_chuck_tracking = int(0)  # # 1 enable chuck pressure tracking
    target_chuck_pressure = float(0.0)     # 0 - max pressure in psi (150)
       
    right_chuck = int(0)   # proximal chuck  toggle=1;  no_action=0
    left_chuck = int(0)    # distal chuck    toggle=1;  no_action=0
        
    enable_balloon_SV = int(0)  # 1 enable balloon pressure solenoid valve tracking
    balloon_SV3_pressure_percent_on = float(0.0)   # 0 - 100.0 %
    balloon_SV5_relief_percent_on = float(0.0)   # 0 - 100.0 %
        
    enable_chuck_SV = int(0)  # 1 enable chuck pressure solenoid valve tracking
    chuck_SV4_pressure_percent_on = float(0.0)   # 0 - 100.0 %
    chuck_SV6_relief_percent_on = float(0.0)   # 0 - 100.0 %
        
    enable_balloon_cal = int(0)  # 1 start zero 
    zero_balloon_pressure = int(0)  #   zero 
    scale_balloon_pressure = int(0)  #   scale 
    balloon_cal_button = int(0)  # 1 start scale of zero
    balloon_reference_pressure = float(0.0)   # 0 - max pressure in psi (150)
        
    enable_chuck_cal = int(0)  # 1 start zero 
    zero_chuck_pressure = int(0)  # 1 start zero 
    scale_chuck_pressure = int(0)  # 1 start zero 
    chuck_cal_button = int(0)  # 1 start zero 
    chuck_reference_pressure = float(0.0)   # 0 - max pressure in psi (150)
    
    right_clamp = int(0)   # proximal clamp    toggle=1;  no_action=0
    left_clamp = int(0)    # distal clamp  toggle=1;  no_action=0
    
    mode = int(0)  # 0=load 1=auto 2= manual 
    k=0
    
    def __init__(self,master=None):
        
        self.master=master
        self.cvrt = CONVERSIONS()

        #print(platform.system()) 
        if (platform.system()=="Windows"):  
            self.ser = serial.Serial( port=SERIAL_WINDOWS_PORT,
            #self.ser = serial.Serial('/dev/ttyUSB0',
                           baudrate=SERIAL_BAUDRATE,
                           parity=serial.PARITY_NONE,
                           stopbits=serial.STOPBITS_ONE
                           )
        else:
            self.ser = serial.Serial(SERIAL_LINUX_PORT,
                           baudrate=SERIAL_BAUDRATE,
                           parity=serial.PARITY_NONE,
                           stopbits=serial.STOPBITS_ONE
                           )

        self.serial_run = True
        self.t=threading.Thread(target = self.tick, daemon=True)
        self.t.start()

    def deinit(self):
        self.serial_run = False 
        time.sleep(SERIAL_DEINIT_SLEEP_SEC)       
        self.ser.close() 
         
    def set_master(self,master):
        self.master=master
        
    
    def uart0_send(self):
      #  buf=struct.pack('ffiiii', self.target_balloon_pressure, self.target_chuck_pressure, self.right_chuck,
      #                  self.left_chuck, self.zero_balloon_pressure, self.zero_chuck_pressure)
        buf=struct.pack('ififiiiffiffiiiifiiiifiii', COM_DATA.enable_balloon_tracking, COM_DATA.target_balloon_pressure, COM_DATA.enable_chuck_tracking, COM_DATA.target_chuck_pressure, 
                                                COM_DATA.right_chuck, COM_DATA.left_chuck, 
                                                COM_DATA.enable_balloon_SV, COM_DATA.balloon_SV3_pressure_percent_on, COM_DATA.balloon_SV5_relief_percent_on,
                                                COM_DATA.enable_chuck_SV, COM_DATA.chuck_SV4_pressure_percent_on, COM_DATA.chuck_SV6_relief_percent_on,
                                                COM_DATA.enable_balloon_cal, COM_DATA.zero_balloon_pressure, COM_DATA.scale_balloon_pressure, COM_DATA.balloon_cal_button, COM_DATA.balloon_reference_pressure, 
                                                COM_DATA.enable_chuck_cal, COM_DATA.zero_chuck_pressure, COM_DATA.scale_chuck_pressure, COM_DATA.chuck_cal_button, COM_DATA.chuck_reference_pressure,
                                                COM_DATA.mode, COM_DATA.right_clamp, COM_DATA.left_clamp)
        try:
            self.ser.write(buf)
        except (serial.SerialException, OSError, TypeError) as exc:
            print(f"[serial] write error: {exc}")
            return
      #  print(COM_DATA.target_balloon_pressure)
      #  print(buf)
        if(COM_DATA.right_chuck==1):   # toggle commands 
             COM_DATA.right_chuck=2 
        if(COM_DATA.left_chuck==1): 
            COM_DATA.left_chuck = 2
        if(COM_DATA.right_clamp==1): 
             COM_DATA.right_clamp=2 
        if(COM_DATA.left_clamp==1): 
            COM_DATA.left_clamp = 2
       
        if COM_DATA.balloon_cal_button==1:
            print(COM_DATA.balloon_cal_button)

        COM_DATA.balloon_cal_button = 0
        COM_DATA.chuck_cal_button = 0
       
       

    def tick(self):
        off_on_str = ["OFF","ON"]
        time.sleep(SERIAL_INIT_SLEEP_SEC)
        #self.master.zero_SV()
        
      
        while self.serial_run:
          #  print(str(self.ser.in_waiting))
            try:
                in_waiting = self.ser.in_waiting
            except (serial.SerialException, OSError, TypeError) as exc:
                # Seen on Linux when USB serial momentarily drops/invalidates.
                print(f"[serial] in_waiting error: {exc}")
                time.sleep(0.25)
                continue

            if in_waiting > 40:
                try:
                    self.ser.read_all()
                except (serial.SerialException, OSError, TypeError) as exc:
                    print(f"[serial] read_all error: {exc}")
                    time.sleep(0.25)
                    continue
                
            if in_waiting == 40:
               # print(self.ser.in_waiting) 
                try:
                    buf = self.ser.read(40)
                    ubuf = struct.unpack('ffbb13sbfbb10s', buf)
                except (serial.SerialException, OSError, TypeError, struct.error) as exc:
                    print(f"[serial] packet read/unpack error: {exc}")
                    time.sleep(0.25)
                    continue
                COM_DATA.current_balloon_pressure   = ubuf[0]
                COM_DATA.current_clamp_pressure     = ubuf[1]
                COM_DATA.right_chuck_state          = ubuf[2]
                COM_DATA.left_chuck_state           = ubuf[3]
                COM_DATA.mitutoyo_val               = ubuf[4]
                COM_DATA.right_clamp_state          = ubuf[5]
                COM_DATA.diameter_val               = ubuf[6]
                COM_DATA.left_clamp_state           = ubuf[7]   
                COM_DATA.get_data                   = ubuf[8]   
                COM_DATA.version                    = ubuf[9]    
                COM_DATA.k=COM_DATA.k+1
                #print(buf)
                     
                if(self.master != None):  
                    self.master.set_cur_press(COM_DATA.current_balloon_pressure)
                    self.master.set_cur_dia(COM_DATA.diameter_val)

                    t = self.cvrt.mit_val_to_position(COM_DATA.mitutoyo_val,"mm")
                    if(t!=None):
                       # if(t>(0.0000)):
                       #     self.master.set_cur_pos(-t) # For reverse Mitutoyo 572-212-20
                       # else:
                        self.master.set_cur_pos(abs(t))    
                        #self.master.set_cur_pos(t)    # For Pos reading Mitutoyo 572-422
                    self.master.set_cur_clamp_press(COM_DATA.current_clamp_pressure)
                    self.master.set_cur_rt_chuck(COM_DATA.right_chuck_state)
                    self.master.set_cur_lft_chuck(COM_DATA.left_chuck_state)
                    self.master.set_cur_rt_clamp(COM_DATA.right_clamp_state)
                    self.master.set_cur_lft_clamp(COM_DATA.left_clamp_state)
                    if(COM_DATA.get_data):
                        self.master.callback_get_data()
                        COM_DATA.get_data = False

                if(COM_DATA.right_chuck==2): 
                    COM_DATA.right_chuck= 0
                if(COM_DATA.left_chuck==2): 
                    COM_DATA.left_chuck = 0
                if(COM_DATA.right_clamp==2): 
                    COM_DATA.right_clamp= 0
                if(COM_DATA.left_clamp==2): 
                    COM_DATA.left_clamp = 0
                
                
                """
                myStr = "Balloon Pressure \t\t{:4.1f} \tpsi\n\n".format(COM_DATA.current_balloon_pressure)
                myStr += "Clamp Pressure \t\t{:3.1f} \tpsi\n".format(COM_DATA.current_clamp_pressure)
                myStr += "Right Chuck \t\t"+off_on_str[COM_DATA.right_clamp_state]+"\n"
                myStr += "Left Chuck  \t\t"+off_on_str[COM_DATA.left_clamp_state]+"\n\n"
                myStr += ("Mitutoyo Reading\t\t" + str(COM_DATA.mitutoyo_val).strip("b.'").lstrip()+"\n")
                myStr += ("Mitutoyo Store\t\t"+off_on_str[COM_DATA.mitutoyo_button]+"\n\n")
                myStr += ("Diameter Reading\t\t{:2.3f} mm".format(COM_DATA.diameter_val)+"\n")
                myStr += ("Diameter Store\t\t"+off_on_str[COM_DATA.diameter_button])            
                """
                
                self.uart0_send()
            time.sleep(SERIAL_TICK_SLEEP_SEC) 
    
    

    