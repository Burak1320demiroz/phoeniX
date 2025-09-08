from typing import Optional
from PyQt6.Qsci import QsciScintilla, QsciLexerPython, QsciLexerJavaScript
from PyQt6.QtGui import QFont, QColor

from qwen_coder.config.settings import AppConfig
from qwen_coder.utils.file_types import FileType


class ProfessionalCodeEditor(QsciScintilla):
    """Professional code editor with advanced features"""

    def __init__(self, config: AppConfig, filepath: str = ""):
        super().__init__()
        self.config = config
        self.filepath = filepath
        self.setup_editor()
        self.setup_lexer()

    def setup_editor(self):
        self.setUtf8(True)
        font = QFont(self.config.font_family, self.config.font_size)
        font.setFixedPitch(True)
        self.setFont(font)
        self.setIndentationsUseTabs(False)
        self.setIndentationWidth(self.config.tab_width)
        self.setTabWidth(self.config.tab_width)
        self.setAutoIndent(True)
        # VSCode-like gutter
        self.setMarginType(0, QsciScintilla.MarginType.NumberMargin)
        self.setMarginWidth(0, "00000")
        self.setMarginLineNumbers(0, self.config.show_line_numbers)
        self.setBraceMatching(QsciScintilla.BraceMatch.SloppyBraceMatch)
        if self.config.highlight_current_line:
            self.setCaretLineVisible(True)
            self.setCaretLineBackgroundColor(QColor("#1e1e1e"))
        # Subtle caret color and width similar to VSCode
        self.setCaretForegroundColor(QColor("#aeafad"))
        self.setCaretWidth(2)
        self.setFolding(QsciScintilla.FoldStyle.BoxedTreeFoldStyle)
        # Indent guides and edge
        self.setIndentationGuides(True)
        self.setIndentationGuidesForegroundColor(QColor("#3b3b3b"))
        self.setIndentationGuidesBackgroundColor(QColor("#1f1f1f"))
        self.setEdgeColumn(100)
        self.setEdgeColor(QColor("#333333"))
        if self.config.show_whitespace:
            self.setWhitespaceVisibility(QsciScintilla.WhitespaceVisibility.WsVisible)
        if self.config.word_wrap:
            self.setWrapMode(QsciScintilla.WrapMode.WrapWord)
        self.setAutoCompletionSource(QsciScintilla.AutoCompletionSource.AcsAll)
        self.setAutoCompletionThreshold(2)
        self.setAutoCompletionCaseSensitivity(False)
        self.setStyleSheet(
            """
            QsciScintilla {
                background-color: #000000; color: #e6f2ff;
                border: none;
                selection-background-color: #264f78; selection-color: #ffffff;
            }
            """
        )

        # Performance lines overlay: use margins to emulate subtle data rails
        # margin 1 thin blue rule, margin 2 thin magenta rule
        self.setMarginsBackgroundColor(QColor("#151515"))
        self.setMarginWidth(1, 2)
        self.setMarginWidth(2, 2)
        self.setMarginMarkerMask(1, 0)
        self.setMarginMarkerMask(2, 0)
        try:
            self.SendScintilla(QsciScintilla.SCI_SETMARGINBACKN, 1, QColor("#113355"))
            self.SendScintilla(QsciScintilla.SCI_SETMARGINBACKN, 2, QColor("#441144"))
        except Exception:
            pass

    def setup_lexer(self):
        if self.filepath:
            lexer_class = FileType.get_lexer_for_file(self.filepath)
            lexer = lexer_class(self)
            lexer.setDefaultPaper(QColor("#1e1e1e"))
            lexer.setDefaultColor(QColor("#d4d4d4"))
            if isinstance(lexer, QsciLexerPython):
                lexer.setColor(QColor("#569cd6"), QsciLexerPython.Keyword)
                lexer.setColor(QColor("#ce9178"), QsciLexerPython.DoubleQuotedString)
                lexer.setColor(QColor("#ce9178"), QsciLexerPython.SingleQuotedString)
                lexer.setColor(QColor("#608b4e"), QsciLexerPython.Comment)
                lexer.setColor(QColor("#4ec9b0"), QsciLexerPython.ClassName)
                lexer.setColor(QColor("#dcdcaa"), QsciLexerPython.FunctionMethodName)
                lexer.setColor(QColor("#b5cea8"), QsciLexerPython.Number)
            if isinstance(lexer, QsciLexerJavaScript):
                # Neon blue & magenta accents
                lexer.setColor(QColor("#00bfff"), QsciLexerJavaScript.Keyword)
                lexer.setColor(QColor("#ff77ff"), QsciLexerJavaScript.DoubleQuotedString)
                lexer.setColor(QColor("#ff77ff"), QsciLexerJavaScript.SingleQuotedString)
                lexer.setColor(QColor("#6a9955"), QsciLexerJavaScript.Comment)
                lexer.setColor(QColor("#b5cea8"), QsciLexerJavaScript.Number)
                try:
                    lexer.setColor(QColor("#4fc1ff"), QsciLexerJavaScript.Function)
                except Exception:
                    pass
            self.setLexer(lexer)

    def get_selected_text_or_all(self) -> str:
        if self.hasSelectedText():
            return self.selectedText()
        return self.text()


