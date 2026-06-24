import sys
import os
from PyQt6.QtCore import QTime, QUrl, Qt
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QSlider, QLabel, QFileDialog, QListWidget, QStyle
)
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput


class MusicPlayer(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Python PyQt6 MP3 Player")
        self.setGeometry(200, 200, 500, 400)

        # Initialize Media Player & Audio Output
        self.player = QMediaPlayer()
        self.audio_output = QAudioOutput()
        self.player.setAudioOutput(self.audio_output)

        # Track State
        self.current_files = []

        # Connect Player Signals to update UI dynamically
        self.player.positionChanged.connect(self.position_changed)
        self.player.durationChanged.connect(self.duration_changed)

        self.init_ui()

    def init_ui(self):
        # Main Layout container
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)

        # 1. Playlist display
        self.playlist_widget = QListWidget()
        self.playlist_widget.itemDoubleClicked.connect(self.play_selected_track)
        main_layout.addWidget(self.playlist_widget)

        # 2. Time Track Labels & Slider
        time_layout = QHBoxLayout()
        self.current_time_label = QLabel("00:00")
        self.total_time_label = QLabel("00:00")
        
        self.timeline_slider = QSlider()
        self.timeline_slider.setOrientation(Qt.Orientation.Horizontal)  # Horizontal orientation
        self.timeline_slider.sliderMoved.connect(self.set_position)

        time_layout.addWidget(self.current_time_label)
        time_layout.addWidget(self.timeline_slider)
        time_layout.addWidget(self.total_time_label)
        main_layout.addLayout(time_layout)

        # 3. Control Buttons (Using Built-in Qt Icons)
        controls_layout = QHBoxLayout()
        
        self.btn_open = QPushButton("Add Songs")
        self.btn_open.clicked.connect(self.open_files)
        
        self.btn_play = QPushButton()
        self.btn_play.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        self.btn_play.clicked.connect(self.play_audio)

        self.btn_pause = QPushButton()
        self.btn_pause.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaPause))
        self.btn_pause.clicked.connect(self.pause_audio)

        self.btn_stop = QPushButton()
        self.btn_stop.setIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_MediaStop))
        self.btn_stop.clicked.connect(self.stop_audio)

        # Volume Controls
        self.volume_label = QLabel("Vol:")
        self.volume_slider = QSlider()
        self.volume_slider.setOrientation(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(70)
        self.audio_output.setVolume(0.7) # Matches slider start value
        self.volume_slider.valueChanged.connect(self.change_volume)

        # Assemble Controls Layout
        controls_layout.addWidget(self.btn_open)
        controls_layout.addWidget(self.btn_play)
        controls_layout.addWidget(self.btn_pause)
        controls_layout.addWidget(self.btn_stop)
        controls_layout.addWidget(self.volume_label)
        controls_layout.addWidget(self.volume_slider)
        
        main_layout.addLayout(controls_layout)

    # --- Core Functionality & Logic ---

    def open_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Open Audio Files", "", "Audio Files (*.mp3 *.wav *.ogg *.m4a)"
        )
        if files:
            for file_path in files:
                if file_path not in self.current_files:
                    self.current_files.append(file_path)
                    file_name = os.path.basename(file_path)
                    self.playlist_widget.addItem(file_name)

    def play_selected_track(self, item):
        row = self.playlist_widget.row(item)
        file_path = self.current_files[row]
        self.player.setSource(QUrl.fromLocalFile(file_path))
        self.player.play()

    def play_audio(self):
        # If player is paused/stopped but a song is selected, resume/play it
        if self.player.source().isEmpty() and self.playlist_widget.count() > 0:
            self.playlist_widget.setCurrentRow(0)
            self.play_selected_track(self.playlist_widget.currentItem())
        else:
            self.player.play()

    def pause_audio(self):
        self.player.pause()

    def stop_audio(self):
        self.player.stop()

    def change_volume(self, value):
        # Qt Audio output accepts scale from 0.0 to 1.0
        self.audio_output.setVolume(value / 100.0)

    def position_changed(self, position):
        # Disable slider updates while dragging to prevent stuttering
        if not self.timeline_slider.isSliderDown():
            self.timeline_slider.setValue(position)
        
        # Convert milliseconds to human-readable format (MM:SS)
        time = QTime(0, 0, 0).addMSecs(position)
        self.current_time_label.setText(time.toString("mm:ss"))

    def duration_changed(self, duration):
        self.timeline_slider.setRange(0, duration)
        time = QTime(0, 0, 0).addMSecs(duration)
        self.total_time_label.setText(time.toString("mm:ss"))

    def set_position(self, position):
        self.player.setPosition(position)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    player_window = MusicPlayer()
    player_window.show()
    sys.exit(app.exec())