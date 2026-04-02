import sys
import requests
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from ecc import Ui_Dialog  # Ensure ecc.py is in the same directory

class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_Dialog()
        self.ui.setupUi(self)

        # Connect buttons to functions
        self.ui.btn_gen_keys.clicked.connect(self.call_api_gen_keys)
        self.ui.btn_sign.clicked.connect(self.call_api_sign)
        self.ui.btn_verify.clicked.connect(self.call_api_verify)

    # ================== GENERATE KEYS ==================
    def call_api_gen_keys(self):
        url = "http://127.0.0.1:5000/api/ecc/generate_keys"
        try:
            print(">>> Calling generate keys API...")
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                QMessageBox.information(self, "Success", data.get("message", "Keys generated!"))
            else:
                QMessageBox.warning(self, "Error", f"Failed to generate keys. Status: {response.status_code}")
        except requests.exceptions.RequestException as e:
            QMessageBox.critical(self, "Connection Error", f"Could not connect to API: {str(e)}")

    # ================== SIGN MESSAGE ==================
    def call_api_sign(self):
        url = "http://127.0.0.1:5000/api/ecc/sign"
        message = self.ui.txtInformation.toPlainText().strip()

        if not message:
            QMessageBox.warning(self, "Input Required", "Please enter a message to sign.")
            return

        payload = {"message": message}

        try:
            print(">>> Calling sign API...")
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                data = response.json()
                signature = data.get("signature", "")
                self.ui.txtSignature.setText(signature)
                QMessageBox.information(self, "Success", "Message signed successfully!")
            else:
                QMessageBox.warning(self, "Error", f"Signing failed. Status: {response.status_code}")
        except requests.exceptions.RequestException as e:
            QMessageBox.critical(self, "Connection Error", str(e))

    # ================== VERIFY SIGNATURE ==================
    def call_api_verify(self):
        url = "http://127.0.0.1:5000/api/ecc/verify"
        message = self.ui.txtInformation.toPlainText().strip()
        signature = self.ui.txtSignature.toPlainText().strip()

        if not message or not signature:
            QMessageBox.warning(self, "Input Required", "Message and Signature cannot be empty.")
            return

        payload = {"message": message, "signature": signature}

        try:
            print(">>> Calling verify API...")
            response = requests.post(url, json=payload)
            if response.status_code == 200:
                data = response.json()
                if data.get("is_verified", False):
                    QMessageBox.information(self, "Result", "✅ Signature is VALID")
                else:
                    QMessageBox.warning(self, "Result", "❌ Signature is INVALID")
            else:
                QMessageBox.warning(self, "Error", f"Verification failed. Status: {response.status_code}")
        except requests.exceptions.RequestException as e:
            QMessageBox.critical(self, "Connection Error", str(e))

# ================== MAIN ENTRY POINT ==================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())