CONFIG=b'''config_version=5
[application]
config/name="QA only"

[input]
jump={
"deadzone": 0.5,
"events": []
}

walk={
"deadzone": 0.5,
"events": [Object(InputEventKey,"physical_keycode":87)]
}
'''
CODE=b'''extends Node
func jumping():
    return Input.is_action_just_pressed("jump")
'''
TASK="Skok nie dziala, przypisz Space do akcji jump"
FILES={"project.godot":CONFIG,"Player.gd":CODE}
EXPECTED=CONFIG.replace(b'"events": []',b'"events": [Object(InputEventKey,"physical_keycode":32)]',1)
