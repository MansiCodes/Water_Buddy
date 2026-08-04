import sys
from PyQt6.QtCore import QPoint, Qt, QTimer
from PyQt6.QtGui import QMovie
from PyQt6.QtWidgets import (
    QApplication,
    QLabel,
    QWidget,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QLineEdit,
    QComboBox,
)


class WaterBuddyWidget(QWidget):

  def __init__(self, gif_path: str, interval_ms: int):
    super().__init__()

    self.gif_path = gif_path
    self.interval_ms = interval_ms

    # Window flags: Frameless, Always on Top, Tool/SubWindow (hidden from taskbar)
    self.setWindowFlags(
        Qt.WindowType.FramelessWindowHint
        | Qt.WindowType.WindowStaysOnTopHint
        | Qt.WindowType.Tool
    )

    # Translucent Background
    self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    # Label & GIF Player
    self.label = QLabel(self)
    self.movie = QMovie(self.gif_path)
    self.label.setMovie(self.movie)

    # Connect frameChanged to check when the animation finishes
    self.movie.frameChanged.connect(self.check_loop)

    # Get GIF dimensions by starting the movie briefly, then resizing the widget
    self.movie.start()
    rect = self.movie.frameRect()
    self.resize(rect.size())
    self.movie.stop()

    # Position at bottom-right of primary screen
    self.position_widget()

    # Show the character immediately on startup
    self.show_reminder()

  def position_widget(self):
    screen = QApplication.primaryScreen().geometry()
    margin = 50
    x = screen.width() - self.width() - margin
    y = screen.height() - self.height() - margin
    self.move(QPoint(x, y))

  def show_reminder(self):
    # Reposition widget (in case resolution or monitor setup changed)
    self.position_widget()
    self.show()
    self.movie.start()

  def check_loop(self, frame_number: int):
    # When the animation reaches its last frame, hide it and set timer to reappear
    if frame_number >= self.movie.frameCount() - 1:
      self.movie.stop()
      self.hide()
      QTimer.singleShot(self.interval_ms, self.show_reminder)


class SettingsWindow(QWidget):

  def __init__(self):
    super().__init__()
    self.setWindowTitle("Water Buddy Settings")
    self.setFixedSize(360, 200)

    # Dark futuristic style sheet for a premium experience
    self.setStyleSheet("""
            QWidget {
                background-color: #0f0f1a;
                color: #cdd6f4;
                font-family: 'Segoe UI', Helvetica, sans-serif;
            }
            QLabel {
                font-size: 14px;
                color: #a6adc8;
            }
            QLabel#title {
                font-size: 20px;
                font-weight: bold;
                color: #00f2fe;
                margin-bottom: 5px;
            }
            QLineEdit {
                background-color: #313244;
                color: #cdd6f4;
                border: 1px solid #45475a;
                border-radius: 6px;
                padding: 8px;
                font-size: 14px;
            }
            QComboBox {
                background-color: #313244;
                color: #cdd6f4;
                border: 1px solid #45475a;
                border-radius: 6px;
                padding: 8px;
                font-size: 14px;
                min-width: 100px;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #313244;
                selection-background-color: #45475a;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4facfe, stop:1 #00f2fe);
                color: #0f0f1a;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00f2fe, stop:1 #4facfe);
            }
        """)

    layout = QVBoxLayout()
    layout.setContentsMargins(25, 20, 25, 25)
    layout.setSpacing(15)

    # Title
    title_label = QLabel("💧 Water Buddy Settings")
    title_label.setObjectName("title")
    title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    layout.addWidget(title_label)

    # Inputs layout
    input_layout = QHBoxLayout()
    label = QLabel("Remind me every:")

    self.interval_input = QLineEdit()
    self.interval_input.setText("30")
    self.interval_input.setPlaceholderText("Enter number")

    self.unit_combobox = QComboBox()
    self.unit_combobox.addItems(["Seconds", "Minutes", "Hours"])
    self.unit_combobox.setCurrentText("Minutes")

    input_layout.addWidget(label)
    input_layout.addWidget(self.interval_input)
    input_layout.addWidget(self.unit_combobox)
    layout.addLayout(input_layout)

    # Spacer
    layout.addStretch()

    # Start button
    self.start_btn = QPushButton("Start Buddy")
    self.start_btn.clicked.connect(self.start_buddy)
    layout.addWidget(self.start_btn)

    self.setLayout(layout)
    self.center_window()

  def center_window(self):
    qr = self.frameGeometry()
    cp = QApplication.primaryScreen().availableGeometry().center()
    qr.moveCenter(cp)
    self.move(qr.topLeft())

  def start_buddy(self):
    text = self.interval_input.text().strip()
    try:
      val = float(text)
      if val <= 0:
        raise ValueError()
    except ValueError:
      # If invalid, default to 30 minutes
      val = 30.0
      self.interval_input.setText("30")
      self.unit_combobox.setCurrentText("Minutes")

    unit = self.unit_combobox.currentText()

    # Calculate interval in milliseconds
    if unit == "Seconds":
      # Enforce a minimum of 10 seconds as requested
      if val < 10.0:
        val = 10.0
        self.interval_input.setText("10")
      interval_ms = int(val * 1000)
    elif unit == "Minutes":
      interval_ms = int(val * 60 * 1000)
    else:  # Hours
      interval_ms = int(val * 3600 * 1000)

    # Start overlay buddy
    self.buddy_widget = WaterBuddyWidget("transparent.gif", interval_ms)
    self.buddy_widget.show()

    # Hide settings panel
    self.hide()


if __name__ == "__main__":
  app = QApplication(sys.argv)
  settings = SettingsWindow()
  settings.show()
  sys.exit(app.exec())