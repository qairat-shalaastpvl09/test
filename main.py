
import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import pyqtSignal, QObject, QTimer

from gui import MainWindow
from data_parser import AvalonParser
from serial_reader import MockReader, RealReader, list_serial_ports

class SerialBridge(QObject):
    """
    Bridge to safe-call GUI updates from non-GUI thread
    """
    data_received = pyqtSignal(dict)
    log_received = pyqtSignal(str)

class AppController:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.window = MainWindow()
        self.bridge = SerialBridge()
        self.reader = None
        self.buffer = ""
        
        # Connect Signals
        self.window.connect_signal.connect(self.start_serial)
        self.window.disconnect_signal.connect(self.stop_serial)
        
        self.bridge.data_received.connect(self.window.update_from_log)
        self.bridge.log_received.connect(self.window.append_log)
        
        # Port Scanner Timer
        self.scan_timer = QTimer()
        self.scan_timer.timeout.connect(self.refresh_ports)
        self.scan_timer.start(2000) # Scan every 2s
        
        # Initial refresh
        self.refresh_ports()
        
        self.window.show()

    def refresh_ports(self):
        # Only refresh if not connected to avoid glitching the combo box while user is selecting
        if not self.window.is_connected:
            ports = list_serial_ports()
            self.window.set_ports(ports)

    def start_serial(self, port_name, baud_rate):
        self.stop_serial()
        
        callback = self.on_serial_data
        
        if port_name == "MOCK":
            print("Starting MOCK reader")
            self.reader = MockReader(callback)
        else:
            print(f"Starting Real Reader on {port_name}")
            self.reader = RealReader(callback, port=port_name, baudrate=baud_rate)
            
        self.reader.start()

    def stop_serial(self):
        if self.reader:
            self.reader.stop()
            self.reader = None

    def on_serial_data(self, text):
        # 1. Send raw text to terminal
        self.bridge.log_received.emit(text)
        
        # 2. Buffering Logic
        self.buffer += text
        
        # Check if we have a full block "LOG ... END"
        # We process all complete blocks in the buffer
        while True:
            start_marker = "LOG"
            end_marker = "END"
            
            start_idx = self.buffer.find(start_marker)
            if start_idx == -1:
                # No start marker, discard junk before potential future start? 
                # Or keep everything just in case? 
                # To be safe against overflow, if buffer is huge and no LOG, trim it.
                if len(self.buffer) > 100000:
                    self.buffer = self.buffer[-1000:]
                break
                
            end_idx = self.buffer.find(end_marker, start_idx)
            if end_idx == -1:
                # We have start, but no end yet. Wait for more data.
                break
            
            # We have a full block
            # Extract including markers, or just inner? Parser parser expects { ... }
            # But specific requirements said "Start after END"
            full_block = self.buffer[start_idx : end_idx + len(end_marker)]
            
            # Remove this block from buffer
            self.buffer = self.buffer[end_idx + len(end_marker):]
            
            # Parse
            # The parser looks for '{' and '}' inside the string passed to it.
            data = AvalonParser.parse_log_block(full_block)
            if data:
                self.bridge.data_received.emit(data)

    
    def run(self):
        sys.exit(self.app.exec_())

if __name__ == "__main__":
    controller = AppController()
    controller.run()
