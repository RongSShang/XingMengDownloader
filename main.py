import sys
import os
import subprocess
from PyQt6.QtCore import QUrl, Qt, QSize, QTimer
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QListWidget, 
                             QListWidgetItem, QProgressBar, QFileDialog, QFrame)
from PyQt6.QtGui import QIcon 
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage, QWebEngineDownloadRequest

# --- 配置常量 ---
HOME_URL = "http://file.rongshangs.top"
TARGET_UA = "pan.baidu.com"
THEME_PURPLE = "#8A2BE2"      # 主强调色
THEME_LIGHT_BG = "#F4ECFF"    # 浅紫背景
THEME_BG = "#FFFFFF"          # 全局白底


# **********************************************
# * 新增函数：获取资源文件的正确路径
# **********************************************
def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

class DownloadItemWidget(QWidget):
    # ... (此部分代码无需修改，保持不变) ...
    """
    高级下载项控件：支持速度显示、暂停、取消、打开位置
    """
    def __init__(self, download_item: QWebEngineDownloadRequest, save_path, parent=None):
        super().__init__(parent)
        self.download_item = download_item
        self.save_path = save_path
        self.last_bytes_received = 0 
        
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(10, 8, 10, 8)
        self.main_layout.setSpacing(4)

        filename = download_item.suggestedFileName() or "未命名文件"
        self.lbl_name = QLabel(filename)
        self.lbl_name.setStyleSheet("font-weight: bold; font-size: 12px; color: #333;")
        self.main_layout.addWidget(self.lbl_name)

        self.pbar = QProgressBar()
        self.pbar.setMaximum(100)
        self.pbar.setValue(0)
        self.pbar.setTextVisible(False)
        self.pbar.setFixedHeight(6)
        self.pbar.setStyleSheet(f"""
            QProgressBar {{ border: none; background: #E0E0E0; border-radius: 3px; }}
            QProgressBar::chunk {{ background-color: {THEME_PURPLE}; border-radius: 3px; }}
        """)
        self.main_layout.addWidget(self.pbar)

        self.info_layout = QHBoxLayout()
        self.lbl_status = QLabel("准备下载...")
        self.lbl_status.setStyleSheet("color: #666; font-size: 10px;")
        self.lbl_speed = QLabel("")
        self.lbl_speed.setStyleSheet(f"color: {THEME_PURPLE}; font-weight: bold; font-size: 10px;")
        
        self.info_layout.addWidget(self.lbl_status)
        self.info_layout.addStretch()
        self.info_layout.addWidget(self.lbl_speed)
        self.main_layout.addLayout(self.info_layout)

        self.btn_layout = QHBoxLayout()
        self.btn_layout.setSpacing(8)
        self.btn_layout.setContentsMargins(0, 4, 0, 0)

        btn_style = f"""
            QPushButton {{
                background-color: white;
                border: 1px solid #DDD;
                border-radius: 4px;
                color: #555;
                font-size: 10px;
                padding: 3px 8px;
            }}
            QPushButton:hover {{ border-color: {THEME_PURPLE}; color: {THEME_PURPLE}; }}
        """

        self.btn_pause = QPushButton("⏸️ 暂停")
        self.btn_pause.setStyleSheet(btn_style)
        self.btn_pause.clicked.connect(self.toggle_pause)

        self.btn_cancel = QPushButton("⏹️ 取消")
        self.btn_cancel.setStyleSheet(btn_style)
        self.btn_cancel.clicked.connect(self.cancel_download)

        self.btn_open = QPushButton("📂 打开位置")
        self.btn_open.setStyleSheet(f"""
            QPushButton {{
                background-color: {THEME_LIGHT_BG};
                border: 1px solid {THEME_PURPLE};
                border-radius: 4px;
                color: {THEME_PURPLE};
                font-size: 10px;
                padding: 3px 8px;
            }}
            QPushButton:hover {{ background-color: {THEME_PURPLE}; color: white; }}
            QPushButton:disabled {{ background-color: #EEE; border-color: #CCC; color: #999; }}
        """)
        self.btn_open.clicked.connect(self.open_file_location)
        self.btn_open.setEnabled(False)

        self.btn_layout.addWidget(self.btn_pause)
        self.btn_layout.addWidget(self.btn_cancel)
        self.btn_layout.addStretch()
        self.btn_layout.addWidget(self.btn_open)
        self.main_layout.addLayout(self.btn_layout)

        self.is_paused = False
        self.download_item.receivedBytesChanged.connect(self.update_progress)
        self.download_item.stateChanged.connect(self.on_state_changed)

        self.speed_timer = QTimer(self)
        self.speed_timer.timeout.connect(self.calculate_speed)
        self.speed_timer.start(1000)

    def calculate_speed(self):
        if self.is_paused or self.download_item.isFinished():
            self.lbl_speed.setText("")
            return

        current_bytes = self.download_item.receivedBytes()
        bytes_diff = current_bytes - self.last_bytes_received
        self.last_bytes_received = current_bytes

        if bytes_diff < 1024:
            speed_str = f"{bytes_diff} B/s"
        elif bytes_diff < 1024 * 1024:
            speed_str = f"{bytes_diff/1024:.1f} KB/s"
        else:
            speed_str = f"{bytes_diff/1024/1024:.1f} MB/s"
        
        self.lbl_speed.setText(speed_str)

    def update_progress(self):
        received = self.download_item.receivedBytes()
        total = self.download_item.totalBytes()
        
        if total > 0:
            percent = int((received / total) * 100)
            self.pbar.setValue(percent)
            recv_mb = received / 1024 / 1024
            total_mb = total / 1024 / 1024
            self.lbl_status.setText(f"{percent}% - {recv_mb:.1f}MB / {total_mb:.1f}MB")
        else:
            recv_mb = received / 1024 / 1024
            self.lbl_status.setText(f"下载中... {recv_mb:.1f}MB")
            
        if received > 0:
            self.btn_open.setEnabled(True)

    def toggle_pause(self):
        if not self.is_paused:
            self.download_item.pause()
            self.is_paused = True
            self.btn_pause.setText("▶️ 继续")
            self.lbl_speed.setText("已暂停")
        else:
            self.download_item.resume()
            self.is_paused = False
            self.btn_pause.setText("⏸️ 暂停")
            self.last_bytes_received = self.download_item.receivedBytes()

    def cancel_download(self):
        self.download_item.cancel()
        self.speed_timer.stop()
        self.lbl_speed.setText("")
        self.btn_pause.setEnabled(False)
        self.btn_cancel.setEnabled(False)
        self.lbl_status.setText("已取消")
        self.lbl_status.setStyleSheet("color: red; font-size: 10px;")

    def on_state_changed(self, state):
        if state == QWebEngineDownloadRequest.DownloadState.DownloadCompleted:
            self.pbar.setValue(100)
            self.speed_timer.stop()
            self.lbl_status.setText("下载完成")
            self.lbl_status.setStyleSheet(f"color: {THEME_PURPLE}; font-size: 10px; font-weight: bold;")
            self.lbl_speed.setText("")
            self.btn_open.setEnabled(True)
            self.btn_pause.setEnabled(False)
            self.btn_cancel.setEnabled(False)
            
        elif state == QWebEngineDownloadRequest.DownloadState.DownloadInterrupted:
            if not self.is_paused: 
                self.speed_timer.stop()
                self.lbl_status.setText("下载中断/失败")
                self.lbl_status.setStyleSheet("color: red; font-size: 10px;")

    def open_file_location(self):
        path = os.path.abspath(self.save_path)
        if not os.path.exists(path):
            folder = os.path.dirname(path)
            if os.path.exists(folder):
                os.startfile(folder)
        else:
            subprocess.run(['explorer', '/select,', path])

class CustomWebEngineView(QWebEngineView):
    def createWindow(self, type_):
        return self

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("星萌空间下载器v1.0")
        self.resize(1150, 750)
        
        try:
            # **********************************************
            # * 关键修复：使用 resource_path 函数获取图标路径
            # **********************************************
            self.setWindowIcon(QIcon(resource_path("icon.png"))) 
        except Exception as e:
            print(f"警告：设置窗口图标失败，请确认 icon.png 文件是否存在且可用。错误: {e}")

        self.active_downloads = [] 
        self.download_path = os.path.join(os.path.expanduser("~"), "Downloads")
        
        self.setup_style()
        self.init_ui()

    # ... (其余代码保持不变) ...

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.browser = CustomWebEngineView()
        self.profile = QWebEngineProfile.defaultProfile()
        self.profile.setHttpUserAgent(TARGET_UA)
        self.profile.downloadRequested.connect(self.handle_download_request)
        
        page = QWebEnginePage(self.profile, self.browser)
        self.browser.setPage(page)
        self.browser.setUrl(QUrl(HOME_URL))
        
        sidebar = QFrame()
        sidebar.setFixedWidth(320) 
        sidebar.setObjectName("Sidebar")
        
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 20, 15, 20)
        sidebar_layout.setSpacing(15)

        tips_container = QWidget()
        tips_container.setObjectName("InfoBox")
        tips_layout = QVBoxLayout(tips_container)
        tips_layout.setContentsMargins(15, 15, 15, 15)
        lbl_tips_title = QLabel("💡 温馨提示")
        lbl_tips_title.setObjectName("BoxTitle")
        lbl_tips_content = QLabel(
            "暂不支持同时选中多个文件，请单独点击下载\n"
            "项目地址：\n"
            "file.rongshangs.top\n"
        )
        lbl_tips_content.setWordWrap(True)
        lbl_tips_content.setObjectName("BoxContent")
        tips_layout.addWidget(lbl_tips_title)
        tips_layout.addWidget(lbl_tips_content)

        manager_container = QWidget()
        manager_container.setObjectName("InfoBox")
        mgr_layout = QVBoxLayout(manager_container)
        mgr_layout.setContentsMargins(10, 15, 10, 15)
        lbl_mgr_title = QLabel("⬇️ 下载队列")
        lbl_mgr_title.setObjectName("BoxTitle")
        self.download_list = QListWidget()
        self.download_list.setObjectName("DownloadList")
        mgr_layout.addWidget(lbl_mgr_title)
        mgr_layout.addWidget(self.download_list)

        path_container = QWidget()
        path_layout = QVBoxLayout(path_container)
        path_layout.setContentsMargins(5, 0, 5, 0)
        self.btn_set_path = QPushButton("更改保存目录")
        self.btn_set_path.setObjectName("BtnPath")
        self.btn_set_path.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_set_path.clicked.connect(self.choose_directory)
        self.lbl_current_path = QLabel(f"保存至: {self.download_path}")
        self.lbl_current_path.setWordWrap(True)
        self.lbl_current_path.setStyleSheet("color: #999; font-size: 10px; margin-top: 5px;")
        path_layout.addWidget(self.btn_set_path)
        path_layout.addWidget(self.lbl_current_path)

        sidebar_layout.addWidget(tips_container)
        sidebar_layout.addWidget(manager_container, stretch=1)
        sidebar_layout.addWidget(path_container)

        main_layout.addWidget(self.browser, stretch=1)
        main_layout.addWidget(sidebar)

    def setup_style(self):
        qss = f"""
        QMainWindow {{ background-color: {THEME_BG}; }}
        
        QFrame#Sidebar {{ background-color: #FFFFFF; border-left: 1px solid #F0F0F0; }}
        QWidget#InfoBox {{ background-color: {THEME_LIGHT_BG}; border-radius: 12px; }}
        
        QLabel#BoxTitle {{ font-family: "Microsoft YaHei"; font-size: 14px; font-weight: bold; color: {THEME_PURPLE}; margin-bottom: 5px; }}
        QLabel#BoxContent {{ font-family: "Microsoft YaHei"; font-size: 12px; color: #555; line-height: 22px; }}
        
        QListWidget#DownloadList {{ border: none; background: transparent; }}
        QListWidget::item {{ border-bottom: 1px solid #EFEFEF; margin-bottom: 5px; }}
        
        QPushButton#BtnPath {{ 
            background-color: {THEME_PURPLE}; color: white; border: none; border-radius: 6px; padding: 8px; font-weight: bold; font-family: "Microsoft YaHei"; 
        }}
        QPushButton#BtnPath:hover {{ background-color: #9B59B6; }}
        """
        self.setStyleSheet(qss)

    def choose_directory(self):
        folder = QFileDialog.getExistingDirectory(self, "选择保存目录", self.download_path)
        if folder:
            self.download_path = folder
            self.lbl_current_path.setText(f"保存至: {folder}")

    def handle_download_request(self, download_item: QWebEngineDownloadRequest):
        QTimer.singleShot(1500, self.trigger_back_navigation)
        
        filename = download_item.suggestedFileName() or "downloaded_file"
        save_path = os.path.join(self.download_path, filename)
        
        download_item.setDownloadDirectory(self.download_path)
        download_item.setDownloadFileName(filename)
        download_item.accept()
        
        self.active_downloads.append(download_item)
        self.add_download_to_list(download_item, save_path)

    def trigger_back_navigation(self):
        if self.browser.history().canGoBack():
            self.browser.back()
        else:
            self.browser.setUrl(QUrl(HOME_URL))

    def add_download_to_list(self, download_item, save_path):
        item = QListWidgetItem(self.download_list)
        item.setSizeHint(QSize(200, 100)) 
        widget = DownloadItemWidget(download_item, save_path)
        self.download_list.addItem(item)
        self.download_list.setItemWidget(item, widget)

if __name__ == "__main__":
    os.environ["QT_FONT_DPI"] = "96"
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())