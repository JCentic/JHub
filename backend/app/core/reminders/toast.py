"""Shows a Windows notification that rings until it is dismissed."""


def show(title: str, message: str) -> None:
    # Imported here, so only the running server ever loads the Windows parts.
    from windows_toasts import (
        AudioSource,
        InteractableWindowsToaster,
        Toast,
        ToastAudio,
        ToastScenario,
        ToastSystemButton,
        ToastSystemButtonAction,
    )

    toast = Toast([title, message], scenario=ToastScenario.Alarm)
    toast.audio = ToastAudio(AudioSource.Alarm, looping=True)
    # Windows treats an alarm without a button as a normal notification.
    toast.AddAction(ToastSystemButton(ToastSystemButtonAction.Dismiss))
    InteractableWindowsToaster("JHub").show_toast(toast)
