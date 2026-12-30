FILES={
'signals.gd':b'extends Node\nsignal started\nsignal finished(value: int)\nfunc trigger():\n    emit_signal("started")\n    finished.emit(1)\n    emit_signal("inherited")\n    # ghost.emit()\n    emit_signal(dynamic_name)\n',
'nested.gd':b'extends Node\nclass Inner:\n    signal hidden\n    func f():\n        hidden.emit()\n'}
