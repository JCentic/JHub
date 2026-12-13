"""Shows a Windows notification."""


def show(title: str, message: str) -> None:
    # Imported here, so only the running server ever loads the Windows parts.
    from windows_toasts import Toast, WindowsToaster

    toast = Toast()
    toast.text_fields = [title, message]
    WindowsToaster("JHub").show_toast(toast)
