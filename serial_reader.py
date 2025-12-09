
import threading
import time
import serial
import serial.tools.list_ports

# Reuse the sample log from the previous mock_serial
SAMPLE_LOG = """LOG\r\n{\r\n \r\n"asic_count": 120,\r\n \r\n"error": 0,\r\n \r\n\r\n\r\n"bin": 6,\r\n \r\n"temp": [  36,  36,  39,  39,  37,  42,  38,  38,  40,  38,  37,  37,  37,  39,  40,  39,  37,  40,  38,  37,  39,  38,  37,  38,  38,  39,  42,  38,  38,  38,  41,  39,  38,  38,  39,  39,  40,  39,  39,  41,  38,  38,  37,  38,  37,  40,  38,  41,  38,  38,  38,  39,  39,  38,  41,  39,  41,  37,  37,  39,  38,  38,  38,  40,  42,  43,  40,  43,  43,  42,  43,  41,  40,  39,  43,  42,  44,  42,  39,  43,  45,  42,  43,  43,  43,  44,  43,  48,  45,  44,  40,  43,  44,  46,  43,  42,  42,  44,  45,  45,  43,  43,  40,  41,  45,  44,  44,  41,  40,  43,  44,  42,  44,  46,  41,  43,  43,  45,  42,  41],\r\n \r\n"volt": [ 292, 297, 299, 282, 287, 289, 287, 291, 295, 297, 295, 296, 290, 292, 287, 290, 289, 286, 279, 277, 275, 289, 291, 290, 280, 283, 286, 285, 281, 279, 292, 291, 291, 293, 295, 297, 285, 285, 287, 286, 277, 278, 274, 274, 276, 283, 282, 286, 294, 294, 295, 289, 287, 292, 297, 294, 293, 289, 291, 292, 295, 292, 290, 294, 293, 292, 291, 293, 290, 293, 293, 294, 285, 283, 289, 281, 281, 283, 278, 282, 281, 283, 281, 282, 288, 288, 291, 291, 292, 293, 291, 289, 292, 293, 297, 295, 281, 280, 284, 284, 290, 287, 289, 294, 294, 281, 281, 285, 285, 286, 287, 291, 292, 294, 287, 289, 291, 294, 299, 300],\r\n \r\n"nonce": [0x736db4d7, 0x300523db, 0x300523db, 0x309aec5f, 0x736db4d7, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x736db4d7, 0x300523db, 0x736db4d7, 0x300523db, 0x300523db, 0x736db4d7, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x736db4d7, 0x300523db, 0x300523db, 0x300523db, 0x736db4d7, 0x309aec5f, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x309aec5f, 0x736db4d7, 0x300523db, 0x309aec5f, 0x736db4d7, 0x736db4d7, 0x309aec5f, 0x300523db, 0x309aec5f, 0x736db4d7, 0x300523db, 0x736db4d7, 0x300523db, 0x300523db, 0x300523db, 0x736db4d7, 0x300523db, 0x736db4d7, 0x300523db, 0x309aec5f, 0x736db4d7, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x309aec5f, 0x300523db, 0x736db4d7, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x736db4d7, 0x300523db, 0x300523db, 0x309aec5f, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x309aec5f, 0x309aec5f, 0x309aec5f, 0x300523db, 0x736db4d7, 0x736db4d7, 0x300523db, 0x736db4d7, 0x300523db, 0x309aec5f, 0x300523db, 0x736db4d7, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x736db4d7, 0x300523db, 0x300523db, 0x300523db, 0x736db4d7, 0x736db4d7, 0x736db4d7, 0x309aec5f, 0x300523db, 0x300523db, 0x736db4d7, 0x300523db, 0x300523db, 0x300523db, 0x300523db, 0x736db4d7, 0x309aec5f, 0x300523db, 0x300523db, 0x309aec5f, 0x736db4d7, 0x300523db, 0x736db4d7, 0x300523db],\r\n \r\n"nonce count": [   0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0],\r\n \r\n"spdlog": [   0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0],\r\n \r\n"ecc": [   0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0,    0],\r\n \r\n"copper": 0\r\n \r\n\r\n\r\n}\r\nEND\r\n"""

def list_serial_ports():
    ports = serial.tools.list_ports.comports()
    return [p.device for p in ports]

class AbstractReader:
    def __init__(self, callback, port=None, baudrate=115200):
        self.callback = callback
        self.port = port
        self.baudrate = baudrate
        self.running = False
        self.thread = None

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._run)
        self.thread.daemon = True
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            # We don't join here to avoid blocking UI if thread is sleeping
            # But normally we should.
            pass

    def _run(self):
        raise NotImplementedError

class MockReader(AbstractReader):
    def _run(self):
        while self.running:
            # Emit data
            try:
                self.callback(SAMPLE_LOG)
            except Exception as e:
                print(f"Mock error: {e}")
            time.sleep(2) # Update every 2 seconds

class RealReader(AbstractReader):
    def _run(self):
        ser = None
        try:
            ser = serial.Serial(self.port, self.baudrate, timeout=1)
            print(f"Opened {self.port} at {self.baudrate}")
            buffer = ""
            while self.running:
                if ser.in_waiting > 0:
                    try:
                        # Read line by line mostly for terminal
                        # But our parser expects blocks. 
                        # We can read chunks and pass them to callback 
                        # OR read lines and assemble.
                        # The user example looks like lines.
                        raw_data = ser.read(ser.in_waiting).decode('utf-8', errors='ignore')
                        self.callback(raw_data)
                    except Exception as e:
                        self.callback(f"Error reading: {e}\n")
                        time.sleep(1)
                else:
                    time.sleep(0.1)
        except Exception as e:
            self.callback(f"Connection error: {e}\n")
        finally:
            if ser and ser.is_open:
                ser.close()
            print("Serial closed")
