"""What the user sees while the app starts: the loading picture, and a window if it cannot start."""
import sys
import traceback


def _close_loading_picture():
    # Exists only in an executable built with the Splash of camera_calibrator.spec.
    try:
        import pyi_splash
    except ImportError:
        return
    if pyi_splash.is_alive():
        pyi_splash.close()


def _has_old_file_error(error):
    while error is not None:
        if type(error).__name__ == "OldVersionError":
            return True
        error = error.__cause__ or error.__context__
    return False


def _both_languages(key, english):
    """No language is chosen yet, so both are shown; english alone if the text file is what failed."""
    try:
        from core.language import LanguageManager
        texts = [LanguageManager.instance().get(key, lang, default=english) for lang in ("ko", "en")]
    except Exception:
        return english
    return "\n".join(dict.fromkeys(texts))


def _show_startup_error(kind, error, trace):
    sys.__excepthook__(kind, error, trace)
    _close_loading_picture()
    if issubclass(kind, KeyboardInterrupt):
        return
    from PySide6.QtWidgets import QApplication, QMessageBox
    app = QApplication.instance() or QApplication(sys.argv)
    text = _both_languages("dialogs.startup_error.text", "The app could not start.")
    if _has_old_file_error(error):
        text += "\n\n" + _both_languages("dialogs.startup_error.old_file", "A settings file is too old.")
    box = QMessageBox(QMessageBox.Critical, "Startup Error", text)
    box.setInformativeText(str(error) or kind.__name__)
    box.setDetailedText("".join(traceback.format_exception(kind, error, trace)))
    box.exec()
    app.quit()


def watch_startup():
    """Until startup_finished(), an uncaught error (imports included) opens a window, not only a traceback."""
    sys.excepthook = _show_startup_error


def startup_finished():
    _close_loading_picture()
    if sys.excepthook is _show_startup_error:
        sys.excepthook = sys.__excepthook__
