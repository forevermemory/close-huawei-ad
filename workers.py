import sys
import time
from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QVBoxLayout, QTextEdit, QProgressBar
)
from PyQt5.QtCore import QRunnable, QThreadPool, pyqtSignal, QObject
from PyQt5.Qt import QMessageBox

import os
import paramiko
import requests
from datetime import datetime
import time
import json
import subprocess
import re

WORKER_CMD_SEARCH = 1
WORKER_CMD_VERSION = 2
WORKER_CMD_SYNC_INSTALL_SHELL = 3

WORKER_CMD_DOWNLOAD = 5
WORKER_CMD_UPDATE_DEVICE_TYPE_INNER = 6
WORKER_CMD_UPDATE_PACKAGE = 7

WORKER_CMD_EXEC_SHELL_DETECH = 8
WORKER_CMD_EXEC_SHELL_ENABLE = 9
WORKER_CMD_EXEC_SHELL_DISABLE = 10

 
# ------------------- 状态管理器 -------------------
# class TaskManager:
#     """管理任务状态，生成Worker"""
#     def __init__(self):
#         self.workers = {} # {task_id: state_manager}
#         self.up_workers = {} # {task_id: state_manager}

#     def get_worker_connect(self, task_id, work_params:dict):
        
#         exist_state = self.workers.get(task_id)
#         if exist_state is None:
#             exist_state = state_manager(host=task_id)
#             exist_state.ssh_params = work_params
            
#             self.workers[task_id] = exist_state 
        
#         # 使用新的参数
#         exist_state.ssh_params = work_params
        
#         worker = Worker_Connect(task_id, state=exist_state)
#         # 任务完成后更新状态
#         # worker.signals.finished.connect(lambda w=worker: self._update_state(task_id, w.state))
#         return worker

#     def get_worker_update_config(self, task_id):
#         exist_state = self.workers.get(task_id)
#         if exist_state is None:
#             return None

#         return Worker_UpdateDeviceConfig(task_id, state=exist_state)
    
#     def get_worker_install(self, task_id):
        
#         exist_state = self.workers.get(task_id)
#         if exist_state is None:
#             return None
        
#         worker = Worker_Install(task_id, state=exist_state)
#         # 任务完成后更新状态
#         return worker

#     def get_worker_clean(self, task_id):

#         exist_state = self.workers.get(task_id)
#         if exist_state is None:
#             return None

#         worker = Worker_Clean(task_id, state=exist_state)
#         return worker
    
#     def get_worker_device_tree(self, task_id):

#         exist_state = self.workers.get(task_id)
#         if exist_state is None:
#             return None

#         worker = Worker_DeviceTree(task_id, state=exist_state)
#         return worker
    
#     def get_worker_common_ssh(self, task_id, fn, fn_params):

#         exist_state = self.workers.get(task_id)
#         if exist_state is None:
#             return None

#         worker = Worker_Common_SSH(task_id, state=exist_state)
#         worker.fn = fn
#         worker.fn_params = fn_params
#         return worker

#     def get_worker_utils(self, fn:int, fn_params:dict):
#         worker = Worker_Utils(fn, fn_params)
#         return worker

#     ########## 
#     def get_worker_upgrade(self, task_id, work_params:dict):
        
#         exist_state = self.up_workers.get(task_id)
#         if exist_state is None:
#             exist_state = state_manager(host=task_id)
#             exist_state.ssh_params = work_params
#             exist_state.up_row = work_params.get("row", 0)

#             self.up_workers[task_id] = exist_state 
        
#         # 使用新的参数
#         exist_state.ssh_params = work_params
#         exist_state.up_cmd = -1 # clear
        
#         worker = Worker_Upgrade(task_id, state=exist_state)
#         return worker
    


# 用于线程安全更新UI
class WorkerSignals(QObject):
    progress = pyqtSignal(int)
    log = pyqtSignal(str)
    search_task_finished = pyqtSignal(list)
    has_new_version = pyqtSignal(str)
    cmd_exec_output = pyqtSignal(dict)



class Worker_Utils(QRunnable):

    def __init__(self, fn:int, fn_params:dict):
        super().__init__()
        self.signals = WorkerSignals()
        self.is_running = True
        
        self.fn = fn
        self.fn_params = fn_params

    def stop(self):
        self.is_running = False

    def my_print(self, s: str):
        self.signals.log.emit(f"{s}")
        
    def _get_item_status(self):

        #####
        _cmd = self.fn_params.get("cmd_status", "")
        # _cmd += " | echo %ERRORLEVEL%"
        
        _result = '?'
        
        # 通过subprocess，执行cmd，并获取输出

        
        try:
            output = subprocess.check_output(_cmd, shell=True, stderr=subprocess.STDOUT, universal_newlines=True)
            output = output.strip()
            print(f"命令输出: {self.fn_params.get('package_name', "")} - {output}")
            ### 有输出是停用状态
            if output:
                _result = 'X'
            else:
                _result = '√'
        except subprocess.CalledProcessError as e:
            _result = '?'
            print(f"执行命令失败: {e}")
            
            if e.returncode == 1:
                _result = '√'

        self.fn_params["result"] = _result
        self.signals.cmd_exec_output.emit(self.fn_params)


    
    def _disable_item(self):

        # 
        _cmd = self.fn_params.get("cmd_disable", "")
        print(f"执行命令: {_cmd}")
        
        _result = '?'
        
        # 通过subprocess，执行cmd，并获取输出
  
        try:
            output = subprocess.check_output(_cmd, shell=True, stderr=subprocess.STDOUT, universal_newlines=True)
            # Package com.huawei.intelligent new state: disabled-user
            
        except subprocess.CalledProcessError as e:
            _result = '?'
            print(f"执行命令失败: {e}")

        # self.fn_params["result"] = _result
        # self.signals.cmd_exec_output.emit(self.fn_params)
        
        self._get_item_status()
        

    def _enable_item(self):

        # 
        _cmd = self.fn_params.get("cmd_enable", "")
        self.my_print(f"执行命令: {_cmd}")
        
        _result = '?'

        # 通过subprocess，执行cmd，并获取输出
  
        try:
            output = subprocess.check_output(_cmd, shell=True, stderr=subprocess.STDOUT, universal_newlines=True)
            # Package com.huawei.intelligent new state: disabled-user
        except subprocess.CalledProcessError as e:
            _result = '?'
            print(f"执行命令失败: {e}")

        # self.fn_params["result"] = _result
        # self.signals.cmd_exec_output.emit(self.fn_params)
        
        # call _get_item_status to update the status after enabling
        self._get_item_status()

        
    def _get_version(self):
        pass
        

    def _version_change_download_install_bat(self):
        pass


    def run(self):

        if self.fn == WORKER_CMD_EXEC_SHELL_DETECH:
            self._get_item_status()
        elif self.fn == WORKER_CMD_EXEC_SHELL_DISABLE:
            self._disable_item()
        elif self.fn == WORKER_CMD_SYNC_INSTALL_SHELL:
            self._version_change_download_install_bat()
            
        elif self.fn == WORKER_CMD_EXEC_SHELL_ENABLE:
            self._enable_item()
        
        elif self.fn == WORKER_CMD_UPDATE_DEVICE_TYPE_INNER:
            self._download_install_files()
        
        


        





