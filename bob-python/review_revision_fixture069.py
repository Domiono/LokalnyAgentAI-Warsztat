"""QA-only ordinary staged draft then newly observed independent callers."""
from pending_revision_fixture065 import FILES,PREP,Q
from review_checks_fixture068 import REVIEW
DEPENDENTS={
 "invoice.py":b"from Price import discount\ndef invoice_total(a,b):\n    return discount(a,b) + 2\n",
 "test_invoice.py":b"from invoice import invoice_total\n\ndef test_invoice():\n    assert invoice_total(100,20) == -1898\n    assert invoice_total(50,5) == -198\n    assert invoice_total(7,2) == -5\n    assert invoice_total(10,0) == 12\n"
}
EXPECTED_DRAFT=b"def discount(a,b):\n    return a * (1.0 - b / 100.0)\n"
BAD_REVISION="Nie zmieniłem poprzedniej propozycji"
REGRESSION="Zatrzymałem zapis: ta poprawka powoduje potwierdzoną utratę"
