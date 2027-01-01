# Root-authored fourth independent fixture: native/Windows parity reproduction, not another blind test.
FILES={
 "taxi.py":"def ride(distance, price=4, pickup=9):\n    return distance * price + pickup\n",
 "trip.py":"from taxi import ride as cost\ncharge = cost(6, per_km=8)\n",
 "report.py":"from taxi import ride as fare\ndef report():\n    return fare(pickup=12)\n",
 "notes.py":"def title(value='Przejazd'):\n    return value\n",
}
GOAL="Możesz mi pomóc z tym projektem?"
EXPECT=("trip.py:2 → taxi.py:1","nieznany argument per_km","report.py:3 → taxi.py:1","brakuje argumentu distance")
# Alternate selected project has different synthetic bytes; old scope must not read any of it.
OTHER={**FILES,"notes.py":"def title(value='Inny projekt'):\n    return value\n"}
