
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QGridLayout, QLabel, QFrame, QHBoxLayout, 
                             QPushButton, QComboBox, QTextEdit, QScrollArea, QSplitter)
from PyQt5.QtGui import QPainter, QBrush, QColor, QFont, QPen
from PyQt5.QtCore import Qt, pyqtSignal
from data_parser import AvalonParser

class ChipWidget(QFrame):
    def __init__(self, index, parent=None):
        super().__init__(parent)
        self.index = index
        self.temp = 0
        self.volt = 0
        self.nonce_error = False
        
        # Use simple box style
        self.setFrameStyle(QFrame.Box | QFrame.Plain)
        self.setLineWidth(1)
        self.setFixedSize(50, 50) # Small square

    def update_data(self, temp, volt, nonce_error):
        self.temp = temp
        self.volt = volt
        self.nonce_error = nonce_error
        self.update() # Trigger repaint

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Determine background color
        if self.nonce_error:
            # Dark grey for error
            bg_color = QColor(100, 100, 100) 
        else:
            bg_color = AvalonParser.get_color_for_temp(self.temp)

        # Draw background
        painter.fillRect(self.rect(), bg_color)
        
        # Draw border
        painter.setPen(QPen(Qt.black, 1))
        painter.drawRect(0, 0, self.width()-1, self.height()-1)

        # Draw text
        # Contrast check
        if self.nonce_error:
           painter.setPen(Qt.white) 
        else:
            painter.setPen(Qt.black)
            
        font = painter.font()
        font.setPointSize(8)
        painter.setFont(font)

        if self.nonce_error:
            painter.drawText(self.rect(), Qt.AlignCenter, "ERR")
        else:
            # Display Temp and Volt
            text = f"T:{self.temp}\nV:{self.volt}"
            painter.drawText(self.rect(), Qt.AlignCenter, text)


class MainWindow(QWidget):
    # Signal to controller to start connection
    connect_signal = pyqtSignal(str, int) # port, baud
    disconnect_signal = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Avalon 1246 Monitor")
        self.resize(1000, 700)
        
        # Main Layout: HBox
        # Left: Chips Grid (Large)
        # Right: Sidebar (Controls + Stats + Terminal)
        self.main_layout = QHBoxLayout(self)
        
        # --- Left Side: Chips ---
        self.grid_container = QWidget()
        self.grid_layout = QGridLayout(self.grid_container)
        self.grid_layout.setSpacing(2)
        
        self.chips = []
        rows = 10
        cols = 12
        
        for i in range(120):
            chip = ChipWidget(i)
            self.chips.append(chip)
            row = i // cols
            col = i % cols
            self.grid_layout.addWidget(chip, row, col)
            
        self.main_layout.addWidget(self.grid_container, 70) 
        
        # --- Right Side: Sidebar ---
        self.sidebar = QWidget()
        self.sidebar_layout = QVBoxLayout(self.sidebar)
        self.main_layout.addWidget(self.sidebar, 30)
        
        # 1. Connection Controls
        self.controls_group = QFrame()
        self.controls_group.setFrameShape(QFrame.StyledPanel)
        self.controls_layout = QVBoxLayout(self.controls_group)
        
        self.label_port = QLabel("Port:")
        self.combo_port = QComboBox()
        self.combo_port.addItem("MOCK") 
        # Real ports will be added by main
        
        self.label_baud = QLabel("Baud Rate:")
        self.combo_baud = QComboBox()
        self.combo_baud.addItems(["9600", "19200", "38400", "57600", "115200"])
        self.combo_baud.setCurrentText("115200")
        
        self.btn_connect = QPushButton("Connect")
        self.btn_connect.clicked.connect(self.on_connect_clicked)
        
        self.controls_layout.addWidget(self.label_port)
        self.controls_layout.addWidget(self.combo_port)
        self.controls_layout.addWidget(self.label_baud)
        self.controls_layout.addWidget(self.combo_baud)
        self.controls_layout.addWidget(self.btn_connect)
        
        self.sidebar_layout.addWidget(self.controls_group)
        
        # 2. Stats Panel
        self.stats_group = QFrame()
        self.stats_group.setFrameShape(QFrame.StyledPanel)
        self.stats_layout = QVBoxLayout(self.stats_group)
        
        self.label_asic_count = QLabel("ASIC Count: 0")
        self.label_max_temp = QLabel("Max Temp: 0")
        self.label_avg_temp = QLabel("Avg Temp: 0")
        self.label_errors = QLabel("Errors: 0")
        
        self.stats_layout.addWidget(self.label_asic_count)
        self.stats_layout.addWidget(self.label_max_temp)
        self.stats_layout.addWidget(self.label_avg_temp)
        self.stats_layout.addWidget(self.label_errors)
        
        self.sidebar_layout.addWidget(self.stats_group)
        
        # 3. Terminal
        self.label_terminal = QLabel("Serial Log:")
        self.sidebar_layout.addWidget(self.label_terminal)
        
        self.terminal = QTextEdit()
        self.terminal.setReadOnly(True)
        # Use a monospace font
        try:
             font = QFont("Monospace")
             font.setStyleHint(QFont.TypeWriter)
             self.terminal.setFont(font)
        except:
             pass
        
        self.sidebar_layout.addWidget(self.terminal)

        self.is_connected = False

    def on_connect_clicked(self):
        if not self.is_connected:
            # Connect
            port = self.combo_port.currentText()
            baud = int(self.combo_baud.currentText())
            self.connect_signal.emit(port, baud)
            # Update UI on successful start (or assume success for now, main will handle errors)
            self.btn_connect.setText("Disconnect")
            self.is_connected = True
            self.combo_port.setEnabled(False)
            self.combo_baud.setEnabled(False)
        else:
            # Disconnect
            self.disconnect_signal.emit()
            self.btn_connect.setText("Connect")
            self.is_connected = False
            self.combo_port.setEnabled(True)
            self.combo_baud.setEnabled(True)

    def set_ports(self, ports):
        current = self.combo_port.currentText()
        self.combo_port.clear()
        self.combo_port.addItem("MOCK")
        for p in ports:
            self.combo_port.addItem(p)
        
        # Restore selection if possible
        index = self.combo_port.findText(current)
        if index >= 0:
            self.combo_port.setCurrentIndex(index)

    def append_log(self, text):
        self.terminal.moveCursor(self.terminal.textCursor().End)
        self.terminal.insertPlainText(text)
        # Auto scroll
        sb = self.terminal.verticalScrollBar()
        sb.setValue(sb.maximum())

    def update_from_log(self, data):
        if not data:
            return

        # Update stats
        count = data.get("asic_count", 0)
        self.label_asic_count.setText(f"ASIC Count: {count}")
        
        temps = data.get("temp", [])
        volts = data.get("volt", [])
        nonces = data.get("nonce", [])
        
        # Calculate stats
        if temps:
            curr_temps = temps[:120] 
            max_t = max(curr_temps)
            avg_t = sum(curr_temps) / len(curr_temps)
            self.label_max_temp.setText(f"Max Temp: {max_t}")
            self.label_avg_temp.setText(f"Avg Temp: {avg_t:.1f}")
            
        # Update chips
        error_count = 0
        for i in range(min(120, len(temps), len(volts), len(nonces))):
            t = temps[i]
            v = volts[i]
            n_str = nonces[i]
            
            is_error = False
            # Check nonce error
            # JSON nonce provided by user might be string or int.
            # Handle user provided "0x0" strings or int 0
            if isinstance(n_str, str):
                if n_str == "0x0" or n_str == "0":
                    is_error = True
            elif isinstance(n_str, int):
                if n_str == 0:
                    is_error = True
                    
            if is_error:
                error_count += 1
                
            self.chips[i].update_data(t, v, is_error)
            
        self.label_errors.setText(f"Errors: {error_count}")
