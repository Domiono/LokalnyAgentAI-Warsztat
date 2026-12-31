FILES={
"old.log":b'normal startup\nFatal signal 11 (SIGSEGV), code 1 (SEGV_MAPERR)\nSIGSEGV repeated stack line\nGL_OUT_OF_MEMORY\nOutOfMemoryError\nprivate detail example@example.invalid\n',
"new.log":b'normal startup\nSIGSEGV\nVK_ERROR_DEVICE_LOST\nANR in test.app\nprivate detail example@example.invalid\n',
"empty.log":b'normal startup\n',
"broken.log":b'\x00binary\n',
}
