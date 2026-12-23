from mainwindow import Ui_MainWindow



import sys
import time

from PyQt5.QtCore import QThreadPool, QThread, Qt
from PyQt5.QtWidgets import QApplication, QLayout, QTableWidget, QTableWidgetItem, QCheckBox, QWidget, QHBoxLayout, QPushButton
from PyQt5.QtWidgets import QDialog, QDialogButtonBox, QFormLayout, QLabel, QVBoxLayout
from PyQt5.QtWidgets import QFileDialog

from PyQt5.Qt import *
from PyQt5.QtGui import QIcon,QColor

import webbrowser
import json
import requests
import os
import subprocess
import platform
from datetime import datetime
from workers import Worker_Utils,WORKER_CMD_EXEC_SHELL_DETECH,WORKER_CMD_EXEC_SHELL_ENABLE,WORKER_CMD_EXEC_SHELL_DISABLE


import csv


csv_content = '''中文名称,包名,状态,分类,功能描述,查询状态命令,启用命令,停用命令
HMS Core,com.huawei.hwid,待确认,HMS Core,这是华为版的谷歌服务，管账号、推送、定位、支付。它的隐私声明里写了，会收集设备信息、已安装应用列表、应用使用情况做安全检测，定位服务开启时还可能收集 WLAN、蓝牙、基站信息用于提升定位精度。停了它，应用市场、华为账号、推送、很多应用的定位和支付都会出问题。,"adb shell ""pm list packages -d | grep com.huawei.hwid""",adb shell pm enable com.huawei.hwid,adb shell pm disable-user --user 0 com.huawei.hwid
用户体验信息检查,com.huawei.android.UEInfoCheck,待确认,上报类,用户体验计划相关信息收集检查；停用后减少体验数据上报，不影响使用,"adb shell ""pm list packages -d | grep com.huawei.android.UEInfoCheck""",adb shell pm enable com.huawei.android.UEInfoCheck,adb shell pm disable-user --user 0 com.huawei.android.UEInfoCheck
日志收集,com.huawei.hiview,待确认,上报类,系统日志和故障信息收集；停用后减少日志上报，售后诊断可能受影响,"adb shell ""pm list packages -d | grep com.huawei.hiview""",adb shell pm enable com.huawei.hiview,adb shell pm disable-user --user 0 com.huawei.hiview
日志上传通道,com.huawei.hiviewtunnel,待确认,上报类,日志上传通道；停用后日志难以自动上传，不影响日常使用,"adb shell ""pm list packages -d | grep com.huawei.hiviewtunnel""",adb shell pm enable com.huawei.hiviewtunnel,adb shell pm disable-user --user 0 com.huawei.hiviewtunnel
CHR上报服务,com.huawei.android.chr,待确认,上报类,通信和网络状态等历史记录上报服务；停用后减少网络诊断上报，一般不影响通话上网,"adb shell ""pm list packages -d | grep com.huawei.android.chr""",adb shell pm enable com.huawei.android.chr,adb shell pm disable-user --user 0 com.huawei.android.chr
故障诊断,com.huawei.hwdiagnosis,待确认,上报类,系统故障诊断和日志收集；停用后减少诊断上报，售后自检可能受影响,"adb shell ""pm list packages -d | grep com.huawei.hwdiagnosis""",adb shell pm enable com.huawei.hwdiagnosis,adb shell pm disable-user --user 0 com.huawei.hwdiagnosis
智能检测,com.huawei.hwdetectrepair,待确认,上报类,硬件自检、智能检测和维修助手相关；停用后自检和检测上报受影响,"adb shell ""pm list packages -d | grep com.huawei.hwdetectrepair""",adb shell pm enable com.huawei.hwdetectrepair,adb shell pm disable-user --user 0 com.huawei.hwdetectrepair
屏幕取词,com.huawei.contentsensor,待确认,感知类,识别屏幕文字和内容提供快捷服务；停用后屏幕取词类功能失效,"adb shell ""pm list packages -d | grep com.huawei.contentsensor""",adb shell pm enable com.huawei.contentsensor,adb shell pm disable-user --user 0 com.huawei.contentsensor
综合传感信息处理平台,com.huawei.msdp,待确认,感知类,汇总传感器感知空间、运动、手势和健康状态；停用后可能影响隔空手势、运动感知和超级终端,"adb shell ""pm list packages -d | grep com.huawei.msdp""",adb shell pm enable com.huawei.msdp,adb shell pm disable-user --user 0 com.huawei.msdp
分布式传感服务,com.huawei.dmsdp,待确认,感知类,跨设备分布式感知和器件虚拟化；停用后跨设备感知和协同功能受影响,"adb shell ""pm list packages -d | grep com.huawei.dmsdp""",adb shell pm enable com.huawei.dmsdp,adb shell pm disable-user --user 0 com.huawei.dmsdp
行为特征认证,com.huawei.behaviorauth,待确认,感知类,根据使用行为做身份和密码安全辅助验证；停用后少一层行为验证，解锁和支付一般不受影响,"adb shell ""pm list packages -d | grep com.huawei.behaviorauth""",adb shell pm enable com.huawei.behaviorauth,adb shell pm disable-user --user 0 com.huawei.behaviorauth
智慧识屏,com.huawei.hitouch,待确认,感知类,双指按压等屏幕内容识别；停用后智慧识屏失效,"adb shell ""pm list packages -d | grep com.huawei.hitouch""",adb shell pm enable com.huawei.hitouch,adb shell pm disable-user --user 0 com.huawei.hitouch
穿戴设备发现,com.huawei.iconnect,待确认,跨设备类,扫描发现华为手表等穿戴设备并提醒连接；停用后不再弹窗提醒配对,"adb shell ""pm list packages -d | grep com.huawei.iconnect""",adb shell pm enable com.huawei.iconnect,adb shell pm disable-user --user 0 com.huawei.iconnect
穿戴设备发现界面,com.huawei.iconnect.ui,待确认,跨设备类,穿戴设备发现的界面部分；停用后连接提醒界面消失,"adb shell ""pm list packages -d | grep com.huawei.iconnect.ui""",adb shell pm enable com.huawei.iconnect.ui,adb shell pm disable-user --user 0 com.huawei.iconnect.ui
跨设备协同,com.huawei.synergy,待确认,跨设备类,手机与穿戴等设备消息和状态同步；停用后跨设备同步失效,"adb shell ""pm list packages -d | grep com.huawei.synergy""",adb shell pm enable com.huawei.synergy,adb shell pm disable-user --user 0 com.huawei.synergy
附近设备发现,com.huawei.nearby,待确认,跨设备类,发现附近华为设备和跨设备服务；停用后附近设备发现和部分分享功能受影响,"adb shell ""pm list packages -d | grep com.huawei.nearby""",adb shell pm enable com.huawei.nearby,adb shell pm disable-user --user 0 com.huawei.nearby
系统资源调度,com.huawei.iaware,保留启用,系统类,AI资源调度和内存回收；停用可能影响流畅度、后台管理和耗电，不建议停,"adb shell ""pm list packages -d | grep com.huawei.iaware""",adb shell pm enable com.huawei.iaware,adb shell pm disable-user --user 0 com.huawei.iaware
省电守护,com.huawei.powergenie,保留启用,系统类,后台省电管理和应用查杀；停用可能影响续航和后台行为，不建议停,"adb shell ""pm list packages -d | grep com.huawei.powergenie""",adb shell pm enable com.huawei.powergenie,adb shell pm disable-user --user 0 com.huawei.powergenie
系统更新,com.huawei.android.hwouc,待确认,系统类,检查、下载和推送系统更新；停用后不再提示更新，安全补丁也不会推送，恢复后才继续,"adb shell ""pm list packages -d | grep com.huawei.android.hwouc""",adb shell pm enable com.huawei.android.hwouc,adb shell pm disable-user --user 0 com.huawei.android.hwouc
推荐引擎,com.huawei.recsys,待确认,推荐类,个性化内容和服务推荐；停用后推荐内容减少,"adb shell ""pm list packages -d | grep com.huawei.recsys""",adb shell pm enable com.huawei.recsys,adb shell pm disable-user --user 0 com.huawei.recsys
智能建议引擎,com.huawei.pengine,待确认,推荐类,情景智能建议和推荐；停用后智能建议减少,"adb shell ""pm list packages -d | grep com.huawei.pengine""",adb shell pm enable com.huawei.pengine,adb shell pm disable-user --user 0 com.huawei.pengine
杂志锁屏,com.huawei.magazine,待确认,推荐类,锁屏杂志图片和资讯推荐；停用后杂志锁屏不更新或不可用,"adb shell ""pm list packages -d | grep com.huawei.magazine""",adb shell pm enable com.huawei.magazine,adb shell pm disable-user --user 0 com.huawei.magazine
情景建议,com.huawei.suggestion,待确认,推荐类,根据场景推送建议和卡片；停用后情景建议减少,"adb shell ""pm list packages -d | grep com.huawei.suggestion""",adb shell pm enable com.huawei.suggestion,adb shell pm disable-user --user 0 com.huawei.suggestion
智慧助手负一屏,com.huawei.intelligent,已停用（已确认）,推荐类,桌面左滑负一屏和情景智能卡片；停用后负一屏消失，不影响正常使用,"adb shell ""pm list packages -d | grep com.huawei.intelligent""",adb shell pm enable com.huawei.intelligent,adb shell pm disable-user --user 0 com.huawei.intelligent
快应用中心,com.huawei.fastapp,待确认,服务类,免安装的快应用入口和跳转；停用后快应用打不开、少广告跳转，正常应用不受影响,"adb shell ""pm list packages -d | grep com.huawei.fastapp""",adb shell pm enable com.huawei.fastapp && adb shell pm unsuspend --user 0 com.huawei.fastapp,adb shell pm disable-user --user 0 com.huawei.fastapp
智能卡片,com.huawei.hicard,待确认,服务类,负一屏和桌面智能卡片内容；停用后智能卡片不显示或不刷新,"adb shell ""pm list packages -d | grep com.huawei.hicard""",adb shell pm enable com.huawei.hicard,adb shell pm disable-user --user 0 com.huawei.hicard
华为注册服务,com.huawei.regservice,待确认,服务类,设备和服务注册相关；停用后减少后台注册请求，一般不影响使用,"adb shell ""pm list packages -d | grep com.huawei.regservice""",adb shell pm enable com.huawei.regservice,adb shell pm disable-user --user 0 com.huawei.regservice
自动注册短信,com.huawei.android.AutoRegSms,待确认,服务类,插卡等场景自动发短信注册服务；停用后不再静默发注册短信,"adb shell ""pm list packages -d | grep com.huawei.android.AutoRegSms""",adb shell pm enable com.huawei.android.AutoRegSms,adb shell pm disable-user --user 0 com.huawei.android.AutoRegSms
华为推送,com.huawei.android.pushagent,保留启用,服务类,接收应用推送通知；停用后应用被杀或息屏时通知可能延迟，你已决定保留,"adb shell ""pm list packages -d | grep com.huawei.android.pushagent""",adb shell pm enable com.huawei.android.pushagent,adb shell pm disable-user --user 0 com.huawei.android.pushagent
小艺语音助手,com.huawei.vassistant,待确认,功能类,语音唤醒和语音助手；停用后小艺不能唤醒和使用,"adb shell ""pm list packages -d | grep com.huawei.vassistant""",adb shell pm enable com.huawei.vassistant,adb shell pm disable-user --user 0 com.huawei.vassistant
智慧视觉扫码,com.huawei.scanner,待确认,功能类,系统扫码、识物和翻译入口；停用后系统扫码识物失效，微信扫码不受影响,"adb shell ""pm list packages -d | grep com.huawei.scanner""",adb shell pm enable com.huawei.scanner,adb shell pm disable-user --user 0 com.huawei.scanner
桌面下拉搜索,com.huawei.ohos.search,待确认,功能类,桌面下拉智慧搜索；停用后下拉搜索失效或打不开,"adb shell ""pm list packages -d | grep com.huawei.ohos.search""",adb shell pm enable com.huawei.ohos.search,adb shell pm disable-user --user 0 com.huawei.ohos.search
华为云空间,com.huawei.hicloud,待确认,功能类,云备份和照片、联系人等云同步；停用后云同步停止，本地数据不受影响,"adb shell ""pm list packages -d | grep com.huawei.hicloud""",adb shell pm enable com.huawei.hicloud,adb shell pm disable-user --user 0 com.huawei.hicloud
查找手机,com.huawei.android.findmyphone,待确认,功能类,丢失后定位、响铃、锁定和远程擦除；停用后手机丢了不能远程定位和擦除,"adb shell ""pm list packages -d | grep com.huawei.android.findmyphone""",adb shell pm enable com.huawei.android.findmyphone,adb shell pm disable-user --user 0 com.huawei.android.findmyphone
'''


# 中文名称,包名,状态,分类,功能描述,查询状态命令,启用命令,停用命令

TABLE_COLS = ["序号", "名称", "状态", "分类", "描述","操作"]

TABLE_COL_NUMBER_CHECK = 0
TABLE_COL_NUMBER_NAME = 1
TABLE_COL_NUMBER_STATUS = 2
TABLE_COL_NUMBER_CATEGORY = 3
TABLE_COL_NUMBER_DESCRIPTION = 4
TABLE_COL_NUMBER_OPERATION = 5



from static.adb import adb
from static.AdbWinApi import AdbWinApi

class Window(QMainWindow, Ui_MainWindow):

    def __init__(self):
        super().__init__()

        self.setupUi(self)

        self.setWindowTitle(f"关闭华为手机广告和隐私收集工具v1.0")
        # _icon_path = get_app_icon_path("app2.ico", app2_icon)
        # self._dll_path = get_dll_path("auto.dll", auto_ssh_dll)
        # self._how_to_path = get_how_to_upgrade("边缘设备软件批量升级操作指南.pdf", how_to_upgrade)
        # self.setWindowIcon(QIcon(_icon_path))
 
         

        # # 加载数据
        # self._sync_mgr = zhipu_device_type_info()
        # self.cur_version_device_type_inner = {}
        
        # # 线程池
        # self.pool = QThreadPool()
        # self.pool.setMaxThreadCount(50)
        # self.work_mgr = TaskManager()
        
        # ### ui设置 
        # self.m_conn_port.setText("22")
        # self.m_conn_username.setText("zhipu")
        # self.m_conn_password.setText("zhipu181030@")
        # self.m_up_default_password.setText("zhipu181030@")
        # # self.m_up_default_password.setText("zhipu123")
        # self.m_conn_password.setText("zhipu123")
        # self.m_param_installer.setText("zhipu")
 

 
        ## 设备列表
        self.m_ad_items.setColumnCount(len(TABLE_COLS))
        self.m_ad_items.setHorizontalHeaderLabels(TABLE_COLS)
        self.m_ad_items.setWordWrap(False)
        self.m_ad_items.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.m_ad_items.setColumnWidth(TABLE_COL_NUMBER_CHECK, 45)
        self.m_ad_items.setColumnWidth(TABLE_COL_NUMBER_NAME, 120)
        self.m_ad_items.setColumnWidth(TABLE_COL_NUMBER_STATUS, 50)
        self.m_ad_items.setColumnWidth(TABLE_COL_NUMBER_CATEGORY, 100)
        self.m_ad_items.setColumnWidth(TABLE_COL_NUMBER_DESCRIPTION, 300)
        self.m_ad_items.setColumnWidth(TABLE_COL_NUMBER_OPERATION, 150)
        # header = self.m_ad_items.horizontalHeader()
        # for column in range(TABLE_COL_NUMBER_OPERATION):
        #     header.setSectionResizeMode(column, QHeaderView.Fixed)
        # header.setSectionResizeMode(TABLE_COL_NUMBER_OPERATION, QHeaderView.Stretch)
        
        # 隐藏垂直表头
        self.m_ad_items.verticalHeader().setVisible(False)

        # 表头点击
        # self.m_ad_items.horizontalHeader().sectionClicked.connect(self._cb_on_table_header_clicked)
        


 

        # # 样式
        # self.tabWidget.setStyleSheet("background-color: rgb(219, 221, 225);")

        # # 表格样式
        # self.m_ad_items.setAlternatingRowColors(True)
        # self.m_ad_items.setStyleSheet("""
        # QTableWidget {
        #     alternate-background-color: rgb(206, 213, 225);
        #     background-color: rgb(195, 201, 213);
        #     color: rgb(4, 34, 113);
        # }
        # """)
        # self.m_ad_items.horizontalHeader().setStyleSheet(
        #     "QHeaderView::section { background-color: rgb(113, 126, 150); color: white; }"
        # )
        
        
        # 表格点击信号

        # itemChanged 添加一条数据也会触发信号
        # self.m_ad_items.itemChanged.connect(self._cb_on_table_item_changed)
        # cellClicked checkbox+数字,点到数字也会触发信号
        # self.m_ad_items.cellClicked.connect(self._cb_on_table_item_changed)

        self.m_ad_items.setEditTriggers(QAbstractItemView.NoEditTriggers)

        # # 版本检测 
        

        self._init_items()

        # 线程池
        self.pool = QThreadPool()
        self.pool.setMaxThreadCount(50)
        
        
        self._write_b_to_file(adb, "adb.exe")
        self._write_b_to_file(AdbWinApi, "AdbWinApi.dll")


    def _write_b_to_file(self, b: bytes, file_path: str):
        program_path = ''
        if getattr(sys, 'frozen', False):
            # 如果是打包后的可执行文件，使用 sys.executable 获取路径
            program_path = os.path.dirname(sys.executable)
        else:
            # 如果是脚本运行，使用 __file__ 获取路径
            program_path = os.path.dirname(os.path.abspath(__file__))
            
        target = os.path.join(program_path, file_path)
        if os.path.exists(target):
            return target
        with open(target, "wb") as f:
            f.write(bytes(b))
        return target
    
    def _get_adb_abs_path(self):
        '''
        获取当前程序所在目录
        '''
        if getattr(sys, 'frozen', False):
            # 如果是打包后的可执行文件，使用 sys.executable 获取路径
            program_path = os.path.dirname(sys.executable)
        else:
            # 如果是脚本运行，使用 __file__ 获取路径
            program_path = os.path.dirname(os.path.abspath(__file__))
            
        return os.path.join(program_path, "adb.exe")
        
    def _cb_on_worker_cmd_exec_output(self, output:dict):
        # print(f"命令执行输出: {output}")

        row_position = output.get("row", -1)
        _result = output.get("result", "?")
        self.m_ad_items.setItem(row_position, TABLE_COL_NUMBER_STATUS, QTableWidgetItem(_result))
            
    
    def _get_worker_utils(self, fn:int, fn_params:dict):
        worker = Worker_Utils(fn, fn_params)
        return worker
        
    def _init_items(self):
        '''
        
        '''
        
        csv_reader = csv.reader(csv_content.splitlines())
        next(csv_reader)  # 跳过表头行
        
        self.items = []
        for row in csv_reader:
            
            row2 = row.copy()
            row2.append(self.items.__len__())  # 添加行号
            self.items.append(row2)
            
            # 添加到表格
            ### 中文名称,包名,状态,分类,功能描述,查询状态命令,启用命令,停用命令
            row_position = self.m_ad_items.rowCount()
            
            # ["序号", "名称", "状态", "分类", "描述","操作"]
            self.m_ad_items.insertRow(row_position)
            self.m_ad_items.setItem(row_position, TABLE_COL_NUMBER_CHECK, QTableWidgetItem(str(row_position + 1)))
            self.m_ad_items.setItem(row_position, TABLE_COL_NUMBER_NAME, QTableWidgetItem(row[0]))
            self.m_ad_items.setItem(row_position, TABLE_COL_NUMBER_STATUS, QTableWidgetItem("?"))
            self.m_ad_items.setItem(row_position, TABLE_COL_NUMBER_CATEGORY, QTableWidgetItem(row[3]))
            
            item = QTableWidgetItem(row[4])
            item.setToolTip(row[4])
            self.m_ad_items.setItem(row_position, TABLE_COL_NUMBER_DESCRIPTION, item)


            ### 重启按钮
            btn_open = QPushButton("Open")
            # btn_open.setFixedSize(24, 24)
            btn_open.setToolTip("自动打开终端连接ssh")
            # 可以连接槽函数
            btn_open.row = row_position  # 给按钮动态添加属性
            btn_open.setFlat(True)              # 去边框更像图标
            btn_open.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                padding: 4px;
            }
            QPushButton:hover {
                background-color: rgb(0, 118, 229);   /* 悬浮背景色 */
                border-radius: 4px;
                color: white;
            }
            """)
            
            btn_open.clicked.connect(lambda _, b=btn_open: self._cb_open_item(b))



            ### 重启按钮
            btn_close = QPushButton("Close")
            # btn_close.setFixedSize(24, 24)
            btn_close.setToolTip("自动打开终端连接ssh")
            # 可以连接槽函数
            btn_close.row = row_position  # 给按钮动态添加属性
            btn_close.setFlat(True)              # 去边框更像图标
            btn_close.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                padding: 4px;
            }
            QPushButton:hover {
                background-color: rgb(0, 118, 229);   /* 悬浮背景色 */
                border-radius: 4px;
                color: white;
            }
            """)
            
            btn_close.clicked.connect(lambda _, b=btn_close: self._cb_close_item(b))

            
            # 用 QWidget + layout 包裹，让按钮居中
            w1 = QWidget()
            layout = QHBoxLayout(w1)
            layout.addWidget(btn_open)
            layout.addWidget(btn_close)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(4)
            layout.setSizeConstraint(QLayout.SetFixedSize)
            w1.setAutoFillBackground(False)
            w1.setStyleSheet("background: transparent;")

            w1.setLayout(layout)
            
            self.m_ad_items.setCellWidget(row_position, TABLE_COL_NUMBER_OPERATION, w1)
    
    
    def _start_worker_with_cmd(self, row:int, item:dict, fn:int):
            package_name = item[1]
                   
            cmd_status = f'''{self._get_adb_abs_path()} shell "pm list packages -d | grep {package_name}" '''
            cmd_enable = f'''{self._get_adb_abs_path()} shell "pm enable {package_name}" '''
            cmd_disable = f'''{self._get_adb_abs_path()} shell "pm disable-user --user 0 {package_name}" '''

            fn_params = {"cmd_status": cmd_status,
                            "cmd_enable": cmd_enable,
                            "cmd_disable": cmd_disable,
                            "package_name": package_name,
                            "row": row
                        }
            # print(f"启动线程执行命令: {fn_params}")

            worker = self._get_worker_utils(fn, fn_params)
            worker.signals.cmd_exec_output.connect(self._cb_on_worker_cmd_exec_output)
            self.pool.start(worker)


    def _cb_open_item(self, btn):

        if not self._refresh_clicked():
            return
        item = []
        try:
            item = self.items[btn.row]
        except Exception as e:
            print(f"打开懒人终端失败: {e}")
            return
        
        self._enable_item(item)

    def _cb_close_item(self, btn):

        if not self._refresh_clicked():
            return
        
        item = []
        try:
            item = self.items[btn.row]
        except Exception as e:
            print(f"关闭懒人终端失败: {e}")
            return

        self._disable_item(item)


    def _disable_item(self, item:dict):
        self._start_worker_with_cmd(item[8], item, WORKER_CMD_EXEC_SHELL_DISABLE)


    def _enable_item(self, item:dict):
        self._start_worker_with_cmd(item[8], item, WORKER_CMD_EXEC_SHELL_ENABLE)


    @pyqtSlot()
    def on_m_btn_close_all_clicked(self):
        if not self._refresh_clicked():
            return
        
        for item in self.items:
            self._disable_item(item)
    
    @pyqtSlot()
    def on_m_btn_test_clicked(self): 

        if not self._refresh_clicked():
            return
        
        for item in self.items: 
            self._start_worker_with_cmd(self.items.index(item) ,item, WORKER_CMD_EXEC_SHELL_DETECH)

    @pyqtSlot()
    def on_m_btn_refresh_clicked(self): 
        self._refresh_clicked()
        
    def _refresh_clicked(self) -> bool:

        ## adb devices
        
        self.m_mobile.setText('none')
        
        output = ''
        try:
            output = subprocess.check_output(f"{self._get_adb_abs_path()} devices", shell=True, stderr=subprocess.STDOUT, universal_newlines=True)
            output = output.strip()
            # print(f"adb devices 输出: {output}")
        except subprocess.CalledProcessError as e:
            print(f"执行命令失败: {e}")
            return False
            
        print(f"adb devices 输出: {output}")
        
        '''
        List of devices attached
        2MM0223B23016141        device
        '''
        
        # 解析
        lines = output.splitlines()
        if len(lines) < 2:
            print("未检测到设备，请检查adb连接")
            return False
        
        device_id = lines[1].split()[0]
        print(f"检测到设备: {device_id}")
        
        ### 获取手机型号
        #  shell getprop ro.product.brand
        
        brand = ''
        try:
            output = subprocess.check_output(f"{self._get_adb_abs_path()} -s {device_id} shell getprop ro.product.brand", shell=True, stderr=subprocess.STDOUT, universal_newlines=True)
            output = output.strip()
            brand = output
        except subprocess.CalledProcessError as e:
            print(f"执行命令失败: {e}")
            return False
        
        # adb shell getprop ro.product.model
        model = ''
        try:
            output = subprocess.check_output(f"{self._get_adb_abs_path()} -s {device_id} shell getprop ro.product.model", shell=True, stderr=subprocess.STDOUT, universal_newlines=True)
            output = output.strip()
            model = output
        except subprocess.CalledProcessError as e:
            print(f"执行命令失败: {e}")
            return False
        
        ## desc
        desc = f"{brand} {model} \n{device_id}"
        
        self.m_mobile.setText(desc)
        
        return True



if __name__ == '__main__':
    # 创建应用程序和对象
    app = QApplication(sys.argv)
    window = Window()

    window.show()
    sys.exit(app.exec_())
    
    # pyuic5 v3-2-2/mainwindow.ui -o mainwindow.py
    
    # -F 单文件, -w 不显示命令行窗口(适用于pyqt,等gui项目), -i 指定图标
    # pyinstaller -F -w  main.py
    # pyinstaller -F -w -i app2.ico main.py
