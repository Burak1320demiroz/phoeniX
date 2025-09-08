from enum import Enum
from pathlib import Path
from PyQt6.Qsci import (
    QsciLexerPython,
    QsciLexerJavaScript,
    QsciLexerHTML,
    QsciLexerCSS,
    QsciLexerJSON,
    QsciLexerMarkdown,
    QsciLexerCPP,
    QsciLexerJava,
    QsciLexerSQL,
    QsciLexerXML,
    QsciLexerYAML,
    QsciLexerBash,
)


# ========================================================
# 📁 FileType Enum — Desteklenen Dosya Türleri ve Uzantıları
# ========================================================
class FileType(Enum):
    """
    🖋️ Desteklenen dosya türleri ve bunlara ait uzantılar.
    Her bir enum değeri: (uzantı_listesi, lexer_sınıfı) formatındadır.
    """

    PYTHON      = ([".py", ".pyw"],              QsciLexerPython)
    JAVASCRIPT  = ([".js", ".jsx", ".mjs", ".ts", ".tsx"], QsciLexerJavaScript)
    HTML        = ([".html", ".htm"],           QsciLexerHTML)
    CSS         = ([".css", ".scss", ".sass"],  QsciLexerCSS)
    JSON        = ([".json"],                   QsciLexerJSON)
    MARKDOWN    = ([".md", ".markdown"],        QsciLexerMarkdown)
    CPP         = ([".cpp", ".cc", ".cxx", ".h", ".hpp"], QsciLexerCPP)
    JAVA        = ([".java"],                   QsciLexerJava)
    SQL         = ([".sql"],                    QsciLexerSQL)
    XML         = ([".xml", ".svg"],            QsciLexerXML)
    YAML        = ([".yaml", ".yml"],           QsciLexerYAML)
    BASH        = ([".sh", ".bash"],            QsciLexerBash)


    # ========================================================
    # 🔍 Yardımcı Metot: Dosya Uzantısına Göre Lexer Seçimi
    # ========================================================
    @classmethod
    def get_lexer_for_file(cls, filepath: str):
        """
        🎯 Verilen dosya yoluna göre uygun lexer sınıfını döndürür.
        Eğer uzantı tanınmazsa, varsayılan olarak Python lexer kullanılır.

        :param filepath: Dosya yolu (örn: 'main.py')
        :return: QsciLexer sınıfı (örn: QsciLexerPython)
        """
        ext = Path(filepath).suffix.lower()

        # Tüm dosya türlerini dolaş, eşleşen uzantıyı ara
        for file_type in cls:
            if ext in file_type.value[0]:
                return file_type.value[1]

        # 🟡 Varsayılan: Python lexer
        return QsciLexerPython


# ========================================================
# 💡 Kullanım Örneği (Opsiyonel — Geliştirici Notu)
# ========================================================
# if __name__ == "__main__":
#     lexer = FileType.get_lexer_for_file("example.js")
#     print(lexer)  # <class 'PyQt6.Qsci.QsciLexerJavaScript'>