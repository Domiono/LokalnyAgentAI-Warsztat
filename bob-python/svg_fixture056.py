GOOD=b'<svg xmlns="http://www.w3.org/2000/svg" width="32px" height="48" viewBox="0 0 32 48" onload="ignored"><use href="#a"/><image href="https://example.com/a.png"/><image href="data:image/png;base64,abc"/><script/><foreignObject/><style/><g style="ignored"/></svg>'
BAD=b'<!DOCTYPE svg [<!ENTITY x SYSTEM "file:///synthetic">]><svg xmlns="http://www.w3.org/2000/svg">&x;</svg>'
FILES={'icon.svg':GOOD,'bad.svg':BAD}
