import pandas as pd
import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def fix_lazada_link(link):
    if link is None:
        return None
    link = link.strip(" \t\n\r")
    if link.endswith('/'):
        link = link[:-1]
    if not link.endswith('.html'):
        link += '.html'
    return link