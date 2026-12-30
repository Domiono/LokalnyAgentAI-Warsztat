FILES={
"project.godot":'config_version=5\n[autoload]\nGlobalData="*res://state.gd"\nNotGlobal="res://other.gd"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n',
"first.gd":"extends Node\nclass_name PlayerController\n",
"sub/second.gd":"extends Node\nclass_name PlayerController # duplicate\n",
"state.gd":"extends Node\nclass_name GlobalData\n",
"other.gd":"extends Node\nclass_name NotGlobal\n",
"comment.gd":'extends Node\n# class_name PlayerController\nvar text = "class_name PlayerController"\n',
"held.gd":'extends Node\nvar text = """\nclass_name PlayerController\n"""\n',
}
