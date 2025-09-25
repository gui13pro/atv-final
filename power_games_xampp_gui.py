import sys
import os
from PyQt5 import QtWidgets, QtGui, QtCore
import mysql.connector
from mysql.connector import Error
from matplotlib.figure import Figure
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas

# ------------------------
# CONFIGURAÇÕES
# ------------------------
HOST = 'localhost'
USER = 'root'
PASSWORD = ''        # se você tem senha no XAMPP coloque aqui
DATABASE = 'gamestore2'
LOGO_PATH = 'logo.png'  # arquivo da logo na mesma pasta

APP_STYLE = """
QWidget { background-color: #ffecec; font-family: Arial; }
QPushButton { background-color: #ff7b7b; color: white; padding: 6px; border-radius: 6px; }
QPushButton:hover { background-color: #ff5a5a; }
QLineEdit { background-color: white; }
QTableWidget { background-color: white; }
QLabel#titleLabel { font-size: 20px; font-weight: bold; }
"""

# ------------------------
# FUNÇÃO DE CONEXÃO
# ------------------------
def get_connection():
    try:
        conn = mysql.connector.connect(
            host=HOST,
            user=USER,
            password=PASSWORD,
            database=DATABASE
        )
        return conn
    except Error as e:
        raise e

# ------------------------
# LOGIN
# ------------------------
class LoginWindow(QtWidgets.QWidget):
    logged_in = QtCore.pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle('Power Games - Login')
        self.setFixedSize(420, 360)
        self.setup_ui()

    def setup_ui(self):
        layout = QtWidgets.QVBoxLayout()

        # Logo
        logo_label = QtWidgets.QLabel(alignment=QtCore.Qt.AlignCenter)
        logo_label.setFixedHeight(120)
        if os.path.isfile(LOGO_PATH):
            pix = QtGui.QPixmap(LOGO_PATH).scaledToHeight(100, QtCore.Qt.SmoothTransformation)
            logo_label.setPixmap(pix)
        else:
            logo_label.setText('<b>POWER GAMES</b>')
            logo_label.setObjectName('titleLabel')
        layout.addWidget(logo_label)

        form = QtWidgets.QFormLayout()
        self.user_input = QtWidgets.QLineEdit()
        self.pass_input = QtWidgets.QLineEdit()
        self.pass_input.setEchoMode(QtWidgets.QLineEdit.Password)
        form.addRow('Usuário:', self.user_input)
        form.addRow('Senha:', self.pass_input)
        layout.addLayout(form)

        self.msg = QtWidgets.QLabel('')
        self.msg.setStyleSheet('color: red')
        layout.addWidget(self.msg)

        btn_layout = QtWidgets.QHBoxLayout()
        login_btn = QtWidgets.QPushButton('Entrar')
        login_btn.clicked.connect(self.try_login)
        quit_btn = QtWidgets.QPushButton('Sair')
        quit_btn.clicked.connect(QtWidgets.qApp.quit)
        btn_layout.addWidget(login_btn)
        btn_layout.addWidget(quit_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def try_login(self):
        username = self.user_input.text().strip()
        password = self.pass_input.text().strip()
        if not username or not password:
            self.msg.setText('Preencha usuário e senha.')
            return
        try:
            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            cur.execute('SELECT senha FROM usuarios WHERE username = %s', (username,))
            row = cur.fetchone()
            cur.close()
            conn.close()

            if row and row['senha'] == password:
                self.logged_in.emit(username)
            else:
                self.msg.setText('Usuário ou senha incorretos.')
        except Exception as e:
            self.msg.setText('Erro ao conectar ao banco. Verifique XAMPP.')
            print('Erro login:', e)

# ------------------------
# TABELAS
# ------------------------
class TableTab(QtWidgets.QWidget):
    def __init__(self, query, headers, parent=None):
        super().__init__(parent)
        self.query = query
        self.headers = headers
        self.setup_ui()

    def setup_ui(self):
        v = QtWidgets.QVBoxLayout()
        self.table = QtWidgets.QTableWidget()
        self.table.setColumnCount(len(self.headers))
        self.table.setHorizontalHeaderLabels(self.headers)
        self.table.horizontalHeader().setStretchLastSection(True)
        v.addWidget(self.table)

        refresh_btn = QtWidgets.QPushButton('Atualizar')
        refresh_btn.clicked.connect(self.load_data)
        v.addWidget(refresh_btn)

        self.setLayout(v)
        self.load_data()

    def load_data(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(self.query)
            rows = cur.fetchall()
            cur.close()
            conn.close()

            self.table.setRowCount(0)
            for r in rows:
                row_idx = self.table.rowCount()
                self.table.insertRow(row_idx)
                for col_idx, val in enumerate(r):
                    self.table.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(val)))
        except Exception as e:
            print('Erro load_data:', e)

# ------------------------
# ADICIONAR CLIENTE
# ------------------------
class AddClienteTab(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        v = QtWidgets.QVBoxLayout()
        form = QtWidgets.QFormLayout()
        self.nome_input = QtWidgets.QLineEdit()
        self.tel_input = QtWidgets.QLineEdit()
        self.email_input = QtWidgets.QLineEdit()
        form.addRow('Nome:', self.nome_input)
        form.addRow('Telefone:', self.tel_input)
        form.addRow('Email:', self.email_input)
        v.addLayout(form)

        self.msg_label = QtWidgets.QLabel('')
        v.addWidget(self.msg_label)

        btn = QtWidgets.QPushButton('Adicionar Cliente')
        btn.clicked.connect(self.add_cliente)
        v.addWidget(btn)

        self.setLayout(v)

    def add_cliente(self):
        nome = self.nome_input.text().strip()
        telefone = self.tel_input.text().strip()
        email = self.email_input.text().strip()
        if not nome or not telefone or not email:
            self.msg_label.setStyleSheet("color:red")
            self.msg_label.setText("Preencha todos os campos")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO clientes (nome, telefone, email) VALUES (%s,%s,%s)",
                        (nome, telefone, email))
            conn.commit()
            cur.close()
            conn.close()
            self.msg_label.setStyleSheet("color:green")
            self.msg_label.setText("Cliente adicionado com sucesso!")
            self.nome_input.clear()
            self.tel_input.clear()
            self.email_input.clear()
        except Exception as e:
            self.msg_label.setStyleSheet("color:red")
            self.msg_label.setText("Erro ao adicionar cliente")
            print(e)

# ------------------------
# ADICIONAR PRODUTO
# ------------------------
class AddProdutoTab(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        v = QtWidgets.QVBoxLayout()
        form = QtWidgets.QFormLayout()
        self.nome_input = QtWidgets.QLineEdit()
        self.preco_input = QtWidgets.QDoubleSpinBox()
        self.preco_input.setMaximum(100000)
        self.preco_input.setDecimals(2)
        self.qtd_input = QtWidgets.QSpinBox()
        self.qtd_input.setMaximum(100000)
        form.addRow('Nome:', self.nome_input)
        form.addRow('Preço:', self.preco_input)
        form.addRow('Quantidade:', self.qtd_input)
        v.addLayout(form)

        self.msg_label = QtWidgets.QLabel('')
        v.addWidget(self.msg_label)

        btn = QtWidgets.QPushButton('Adicionar Produto')
        btn.clicked.connect(self.add_produto)
        v.addWidget(btn)

        self.setLayout(v)

    def add_produto(self):
        nome = self.nome_input.text().strip()
        preco = self.preco_input.value()
        quantidade = self.qtd_input.value()
        if not nome:
            self.msg_label.setStyleSheet("color:red")
            self.msg_label.setText("Preencha o nome do produto")
            return
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("INSERT INTO produtos (nome, preco, quantidade) VALUES (%s,%s,%s)",
                        (nome, preco, quantidade))
            conn.commit()
            cur.close()
            conn.close()
            self.msg_label.setStyleSheet("color:green")
            self.msg_label.setText("Produto adicionado com sucesso!")
            self.nome_input.clear()
            self.preco_input.setValue(0)
            self.qtd_input.setValue(0)
        except Exception as e:
            self.msg_label.setStyleSheet("color:red")
            self.msg_label.setText("Erro ao adicionar produto")
            print(e)

# ------------------------
# GRÁFICO
# ------------------------
class ChartTab(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        v = QtWidgets.QVBoxLayout()
        self.figure = Figure(figsize=(5,4))
        self.canvas = FigureCanvas(self.figure)
        v.addWidget(self.canvas)

        btn = QtWidgets.QPushButton('Gerar gráfico de estoque')
        btn.clicked.connect(self.plot)
        v.addWidget(btn)
        self.setLayout(v)
        self.plot()

    def plot(self):
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute('SELECT nome, quantidade FROM produtos')
            rows = cur.fetchall()
            cur.close()
            conn.close()

            names = [r[0] for r in rows]
            quantities = [r[1] for r in rows]

            self.figure.clear()
            ax = self.figure.add_subplot(111)
            ax.bar(names, quantities)
            ax.set_title('Estoque de Produtos')
            ax.set_ylabel('Quantidade')
            ax.set_xticklabels(names, rotation=45, ha='right')
            self.canvas.draw()
        except Exception as e:
            print('Erro plot:', e)

# ------------------------
# JANELA PRINCIPAL
# ------------------------
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, username):
        super().__init__()
        self.username = username
        self.setWindowTitle(f'Power Games - Painel ({username})')
        self.resize(1100, 650)
        self.setup_ui()

    def setup_ui(self):
        tabs = QtWidgets.QTabWidget()

        # Abas
        tabs.addTab(TableTab('SELECT nome FROM clientes', ['Nome']), 'Clientes - Nomes')
        tabs.addTab(TableTab('SELECT telefone FROM clientes', ['Telefone']), 'Clientes - Telefones')
        tabs.addTab(TableTab('SELECT email FROM clientes', ['Email']), 'Clientes - Emails')
        tabs.addTab(TableTab('SELECT * FROM clientes', ['ID','Nome','Telefone','Email']), 'Clientes - Todos')
        tabs.addTab(TableTab('SELECT nome FROM produtos', ['Nome Produto']), 'Produtos - Nome')
        tabs.addTab(TableTab('SELECT preco FROM produtos', ['Preço']), 'Produtos - Preço')
        tabs.addTab(TableTab('SELECT quantidade FROM produtos', ['Quantidade']), 'Produtos - Qtd')
        tabs.addTab(TableTab('SELECT * FROM produtos', ['ID','Nome','Preço','Qtd']), 'Produtos - Todos')
        tabs.addTab(AddClienteTab(), 'Adicionar Cliente')
        tabs.addTab(AddProdutoTab(), 'Adicionar Produto')
        tabs.addTab(ChartTab(), 'Gráfico')
        tabs.addTab(QtWidgets.QLabel('Logout clicando em fechar a janela', alignment=QtCore.Qt.AlignCenter), 'Logout')

        self.setCentralWidget(tabs)

# ------------------------
# EXECUÇÃO
# ------------------------
if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    app.setStyleSheet(APP_STYLE)

    login = LoginWindow()
    main_window = None  # manter referência global

    def show_main(username):
        global main_window
        main_window = MainWindow(username)
        main_window.show()
        login.close()

    login.logged_in.connect(show_main)
    login.show()
    sys.exit(app.exec_())
