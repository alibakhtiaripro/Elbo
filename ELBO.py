from PySide6.QtWidgets import QApplication,QCheckBox,QWidget, QLabel, QTextEdit, QPushButton, QVBoxLayout, QFileDialog
from PySide6.QtCore import QObject, Signal, QThread
from PySide6.QtGui import QMovie
import pandas as pd
from difflib import SequenceMatcher
from rapidfuzz.distance import DamerauLevenshtein
from sentence_transformers import SentenceTransformer, util
import sys, os
from sklearn.cluster import DBSCAN
from PySide6.QtGui import QIcon


app = QApplication([])


def resource_path(relative_path):
    base = getattr(sys, '_MEIPASS', os.path.abspath("."))
    return os.path.join(base, relative_path)


class ModelLoader(QObject):
    finished = Signal(object)

    def run(self):
        model = SentenceTransformer("msmarco-MiniLM-L6-cos-v5")
        self.finished.emit(model)

splash = QLabel()
splash_movie = QMovie(resource_path("assets/Elbo Logo.gif"))
splash.setMovie(splash_movie)
splash_movie.start()
splash.show()

window = QWidget()
window.setStyleSheet("""
    QWidget{
    width:400px;
    height:50px;
    background-color:#323436;
    }
    QTextEdit {
    border-color: #121212;
    border-style: solid;
    border-width: 2px;
    border-radius: 8px;
    color: white;
    background-color:#323436;
    }
    QTextEdit QScrollBar:vertical {
    background: #155709;
    width: 6px;
    }

    QTextEdit QScrollBar::handle:vertical {
        background: #155709;
        border-radius: 6px;
        min-height: 20px;
    }

    QTextEdit QScrollBar::handle:vertical:hover {
        background: #1b750b;
    }

    QTextEdit QScrollBar::add-line:vertical,
    QTextEdit QScrollBar::sub-line:vertical {
        height: 0px;
    }
    QPushButton {
    Width: 35%;
    position:center;
    background-color:#155709;
    color:#FFFFFF;
    }
    QPushButton:hover {
    background-color: #238f10;
    scale:0.9;
    }
    QCheckBox {
    background-color:#323436;
    border-color: #707070;
    color:white;
    }
    QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #666;
    background-color: #2b2b2b;
}

QCheckBox::indicator:checked {
    background-color: #4caf50;
    border: 1px solid #4caf50;
}

QCheckBox::indicator:hover {
    border: 1px solid #888;
    }
    QLabel#status {
    color: white;
    }
""")

class MainBridge(QObject):
    def finish_loading(self, model):
        global en_model
        en_model = model
        splash.close()
        window.show()

bridge = MainBridge()

def start_model_loading():
    global loader_thread, loader_worker
    loader_thread = QThread()
    loader_worker = ModelLoader()
    loader_worker.moveToThread(loader_thread)
    loader_thread.started.connect(loader_worker.run)
    loader_worker.finished.connect(bridge.finish_loading)
    loader_worker.finished.connect(loader_thread.quit)
    loader_thread.start()

start_model_loading()

layout = QVBoxLayout()
butt = QPushButton("clickandra")
textb = QTextEdit()
sim_c = QCheckBox("Group keywords with similar letters")
mean_c = QCheckBox("Group semantically similar keywords")
intent_c = QCheckBox("Group keywords with similar intent")
status_label = QLabel("")
status_label.setObjectName("status")
kw = []

anim_label = QLabel(window)
anim = QMovie(resource_path("assets/Back(1).gif"))
anim_label.setMovie(anim)
anim_label.setScaledContents(True)
anim_label.hide()


class Worker(QObject):
    finished = Signal(str)

    def __init__(self, path, kw):
        super().__init__()
        self.path = path
        self.kw = kw

    def run(self):
        try:
            if not self.path:
                self.finished.emit("")  # user cancelled the save dialog, no status needed
                return
            wrapitall(self.kw, self.path)
            self.finished.emit("Done!")
        except Exception as e:
            self.finished.emit(f"Error: {e}")


def on_processing_finished(message):
    if message:
        status_label.setText(message)


def start_proecessing():
    path, _ = QFileDialog.getSaveFileName(window, "Please select the address to save the file", "keywords.xlsx", "excel files (*.xlsx)")
    global thread, worker

    anim_label.resize(window.size())
    anim_label.move(0, 0)
    anim_label.raise_()
    anim_label.show()
    anim.start()

    thread = QThread()
    worker = Worker(path, kw)
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    worker.finished.connect(thread.quit)
    worker.finished.connect(lambda: thread.wait())
    worker.finished.connect(anim.stop)
    worker.finished.connect(anim_label.hide)
    worker.finished.connect(on_processing_finished)
    thread.start()


def keyword_list():
    global kw
    texter = textb.toPlainText()
    kw = [line.strip() for line in texter.split("\n") if line.strip()]
    status_label.setText("")


def dup(ldup):
    l2 = []
    for i in range(len(ldup)-1):
        for j in range(i+1, len(ldup)):
            if ldup[j] == ldup[i]:
                l2.append(j)
    y = [ldup[k] for k in range(len(ldup)) if k not in l2]
    return y


def sim(lsim):
    d1 = {}
    ud = {}
    id = 1
    for i in range(len(lsim)-1):
        for j in range(i+1, len(lsim)):
            if DamerauLevenshtein.normalized_similarity(lsim[i], lsim[j]) >= 0.70:
                if lsim[i] in d1:
                    d1[lsim[j]] = d1[lsim[i]]
                elif lsim[j] in d1:
                    d1[lsim[i]] = d1[lsim[j]]
                else:
                    d1[lsim[i]] = id
                    d1[lsim[j]] = id
                    id = id+1
    for uk in lsim:
        if uk not in d1:
            ud[uk] = "Unmatched"
    mud = d1 | ud
    return mud


def mean(lmean):
    d1 = {}
    ekw = en_model.encode(lmean)
    clustering = DBSCAN(eps=0.21, min_samples=2, metric="cosine")
    labels = clustering.fit_predict(ekw)
    d2 = {}
    for keyword, label in zip(lmean, labels):
        if label not in d1:
            d1[label] = []
        d1[label].append(keyword)
    for label, keyword_list in d1.items():
        for key in keyword_list:
            d2[key] = label
    return d2


def intent(li):
    com = ["iphone 16 price", "best budget laptop 2026", "nike vs adidas running shoes",
           "samsung s24 vs iphone 16", "top rated wireless headphones", "cheapest flights to paris",
           "how much does a used car cost", "best credit cards for beginners", "reviews for dyson vacuum",
           "is the ps5 worth it", "iphone 16 vs iphone 15", "affordable gaming laptops",
           "best budget phones 2026"]
    info = ["how to change a flat tire", "what causes migraines", "why is the sky blue",
            "how does solar energy work", "guide to learning python", "what is inflation",
            "symptoms of the flu", "how do vaccines work", "history of the roman empire",
            "how to tie a tie", "what is machine learning", "tips for better sleep",
            "how to train a puppy"]
    tran = ["buy iphone 16", "order pizza online", "book flight to london", "download adobe reader",
            "preorder playstation 6", "sign up for netflix", "rent a car in dubai",
            "subscribe to spotify premium", "purchase concert tickets", "install chrome browser",
            "buy nike running shoes online", "get a quote for car insurance"]
    nav = ["facebook login", "youtube", "amazon homepage", "spotify web player", "bbc news homepage",
           "nike store", "gmail sign in", "netflix app", "paypal official site", "twitter login",
           "apple store website", "reddit homepage", "linkedin login"]
    ce = en_model.encode(com)
    ie = en_model.encode(info)
    te = en_model.encode(tran)
    ne = en_model.encode(nav)
    lie = en_model.encode(li)
    lid = {}

    for x in range(len(lie)):
        mid = {}
        mid["C"] = max(util.cos_sim(lie[x], y) for y in ce)
        mid["I"] = max(util.cos_sim(lie[x], z) for z in ie)
        mid["N"] = max(util.cos_sim(lie[x], n) for n in ne)
        mid["T"] = max(util.cos_sim(lie[x], t) for t in te)
        if max(mid.values()) >= 0.05:
            lid[li[x]] = max(mid, key=mid.get)
        else:
            lid[li[x]] = "unmatched"
    return lid


def wrapitall(kw, path):
    dd = dup(kw)
    dde = pd.DataFrame(dd, columns=["keywords"])
    if sim_c.isChecked():
        sm = sim(kw)
        sme = pd.DataFrame(list(sm.items()), columns=["keywords", "Group"])
    if mean_c.isChecked():
        mn = mean(kw)
        mne = pd.DataFrame(list(mn.items()), columns=["keywords", "Group"])
    if intent_c.isChecked():
        it = intent(kw)
        ite = pd.DataFrame(list(it.items()), columns=["keywords", "Group"])

    with pd.ExcelWriter(path) as writer:
        dde.to_excel(writer, sheet_name="deduped", index=False)
        if sim_c.isChecked():
            sme.to_excel(writer, sheet_name="similar ones", index=False)
        if mean_c.isChecked():
            mne.to_excel(writer, sheet_name="meaning wise", index=False)
        if intent_c.isChecked():
            ite.to_excel(writer, sheet_name="intent based", index=False)

window.setWindowIcon(QIcon(resource_path("assets/icon.ico")))

txt = textb.textChanged.connect(keyword_list)
button = butt.clicked.connect(start_proecessing)

layout.addWidget(textb)
layout.addWidget(sim_c)
layout.addWidget(mean_c)
layout.addWidget(intent_c)
layout.addWidget(butt)
layout.addWidget(status_label)
window.setLayout(layout)
app.exec()