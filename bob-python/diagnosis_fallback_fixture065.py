TASK="Przycisk nie reaguje, znajdz przyczyne"
FILES={"core/logic.py":"def handle_click(state):\n    return (state + 1\n",
       "panel.py":"from core.logic import handle_click as click\nresult = click(1)\n",
       "button_click_event.py":"# button click input pressed action event\npass\n"}
