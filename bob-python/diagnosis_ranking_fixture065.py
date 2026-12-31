"""Fresh synthetic project cases distinct from the initial implementation example.

Expected editable module is the actually called implementation in each fixture;
decoys contain filename/comment/quoted symptom terms but no relevant behavior.
"""
CASES=[
 ("Koszyk z rabatem nie liczy ceny", "engine/core.py", {
  "cart_checkout_discount_price.py":"# cart checkout discount price total sum amount coupon\npass\n",
  "screen.py":"from engine.core import coupon_total as total\nresult = total(100,20)\n",
  "engine/core.py":"def coupon_total(a,b):\n    return a*(1-b)\n"}),
 ("Aplikacja nie zapisuje pliku", "engine.py", {
  "save_storage_write_persist.py":"message = 'save storage write persist store'\n",
  "controller.py":"import engine as backend\nresponse = backend.save_record(4)\n",
  "engine.py":"def save_record(data):\n    return False\n"}),
 ("Po zmianie kamera drga, popraw", "core/optics.gd", {
  "camera_jitter_smoothing_velocity.gd":"extends Node\n# camera jitter smoothing velocity interpolation animation\n",
  "screen.gd":'extends Node\nconst Optics = preload("res://core/optics.gd")\nfunc step(delta):\n    Optics.update_camera(delta)\n',
  "core/optics.gd":"extends RefCounted\nfunc update_camera(dt):\n    return dt*2\n"}),
 ("Gracz chodzi na palcach, problem ze stopą", "core/pose.gd", {
  "walk_gait_foot_toe_heel.gd":"extends Node\n# walk gait foot toe heel locomotion posture contact skeleton\n",
  "avatar.gd":'extends Node\nconst Pose = preload("res://core/pose.gd")\nfunc step(dt):\n    var foot = Pose.compute_pose(dt)\n',
  "core/pose.gd":"extends RefCounted\nfunc compute_pose(dt):\n    return dt+0.4\n"}),
 ("Przycisk nie reaguje, nie działa kliknięcie", "core/logic.py", {
  "button_click_input_pressed_event.py":"# button click input pressed action event\npass\n",
  "panel.py":"from core.logic import handle_click as click\nresult = click(1)\n",
  "core/logic.py":"def handle_click(state):\n    return None\n"}),
 ("Dźwięk nie działa, popraw głośność", "core/signal.py", {
  "audio_sound_volume_playback.py":"fake = 'audio sound volume playback'\n",
  "tests/test_volume.py":"from core.signal import play_audio as play\nresult = play(0.5)\n",
  "core/signal.py":"def play_audio(level):\n    return 0\n"}),
 ("Problem z rezerwacją dat", "core/calendar.py", {
  "reservation_booking_date_availability.py":"# reservation booking date availability time start end calendar\n",
  "main.py":"import core.calendar as logic\nresult = logic.booking_date(1)\n",
  "core/calendar.py":"def booking_date(day):\n    return 0\n"}),
 ("Postać nie reaguje na kolizje", "core/mesh.gd", {
  "character_player_collision_collider_contact.gd":"extends Node\n# character player collision collider intersection contact\n",
  "actor.gd":'extends Node\nvar Physics = load("res://core/mesh.gd")\nfunc step(dt):\n    Physics.collision(dt)\n',
  "core/mesh.gd":"extends RefCounted\nfunc collision(dt):\n    return 0\n"}),
]
