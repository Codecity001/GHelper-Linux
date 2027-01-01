"""panelGamma: Visual Mode, colour temperature, gamut and flicker-free dimming (Settings.InitVisual).

Upstream drives AsusSplendid; here the same three combo boxes apply ICC profiles generated from the panel's EDID
(backend/color_visual.py) through the desktop (KDE kscreen-doctor, GNOME/X11 colord), Night Light for Eyecare,
and direct Wayland gamma ramps on Niri. Flicker-free dimming scales the RGB gamma gains (40%–100%).
Hidden when the desktop cannot load a profile or control gamma."""
from __future__ import annotations

import logging

from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from ...backend import color_visual as cv
from ...backend import display
from ..theme import Slider, combo, px, title_row
from .base import Section, cell, panel, table

log = logging.getLogger("ghelper")

HDR_TEXT = "Visual Modes are not available when HDR is active"


class VisualSection(Section):
    def __init__(self, win):
        super().__init__(win)
        self.vc = cv.bind(self.ctl)
        w, lay = panel(px(20), px(11), px(20), px(11))             # Padding(20, 11, 20, 11)
        hdr, _ = title_row("icons8-brightness-32.png", "Visual Mode")
        lay.addWidget(hdr)
        g = table(3, pad=px(3))
        self.combo = combo(px(48))                                       # comboVisual
        self.temp = combo(px(48))                                        # comboColorTemp
        self.gamut = combo(px(48))                                       # comboGamut
        self.combo.setToolTip("Default: your gamut and color temperature\nVivid: the panel's full native gamut\n"
                              f"Eyecare: warm white ({cv.EYECARE_K} K), Night Light where the desktop has one\n"
                              "Disabled: no profile, no color changes")
        self.temp.setToolTip("Color temperature of the white point (a VCGT in the display profile)")
        self.gamut.setToolTip("Native: full panel gamut, untouched\nsRGB: color-accurate sRGB (clamped to the "
                              "panel's real primaries)\nDCIP3: treat untagged content as DCI-P3")
        for c, col in ((self.combo, 0), (self.temp, 1), (self.gamut, 2)):
            g.addWidget(cell(c, px(4), px(4), px(4), px(4)), 0, col)
        self.gamut_cell = g.itemAtPosition(0, 2).widget()
        lay.addLayout(g)
        self.table_w = [self.combo.parentWidget(), self.temp.parentWidget(), self.gamut_cell]
        self.dim_box = QWidget()
        dlay = QVBoxLayout(self.dim_box)
        dlay.setContentsMargins(px(4), px(6), px(4), px(2))
        dlay.setSpacing(px(2))
        drow = QHBoxLayout()
        drow.setContentsMargins(0, 0, 0, 0)
        self.dim_label = QLabel("Flicker-Free Dimming")
        self.dim_value = QLabel(f"{cv.DIMMING_MAX}%")
        self.dim_value.setObjectName("dark")
        drow.addWidget(self.dim_label)
        drow.addStretch(1)
        drow.addWidget(self.dim_value)
        dlay.addLayout(drow)
        self.dim_slider = Slider(cv.DIMMING_MIN, cv.DIMMING_MAX, 1)
        self.dim_slider.setPageStep(5)
        self.dim_slider.setValue(cv.DIMMING_MAX)
        self.dim_slider.setToolTip(
            "Software gamma dimming (40%–100%). Keep hardware backlight higher to reduce OLED PWM flicker.")
        dlay.addWidget(self.dim_slider)
        lay.addWidget(self.dim_box)
        self.label = QLabel(HDR_TEXT)                              # labelVisual
        self.label.setObjectName("tip")
        self.label.setWordWrap(True)
        self.label.setContentsMargins(px(4), px(4), px(4), px(4))
        self.label.hide()
        lay.addWidget(self.label)
        self.lay.addWidget(w)
        self._fill()
        self.combo.currentIndexChanged.connect(self.set_visual)
        self.temp.currentIndexChanged.connect(self.set_visual)
        self.gamut.currentIndexChanged.connect(self.set_gamut)
        self.dim_slider.valueChanged.connect(self._dim_label)
        self.dim_slider.sliderReleased.connect(self.set_dimming)

    slow = True                 # HDR state: the Screen section's prefetch() has just read it

    def _fill(self):
        for c, items in ((self.combo, self.vc.visual_modes()), (self.temp, self.vc.temperatures()),
                         (self.gamut, self.vc.gamut_modes())):
            c.blockSignals(True)
            c.clear()
            for k, text in items.items():
                c.addItem(text, k)
            c.blockSignals(False)
        self.gamut_cell.setVisible(self.gamut.count() > 1)

    def _dim_label(self, v: int):
        self.dim_value.setText(f"{v}%")

    def present(self) -> bool:
        return not self.ctl.cfg.get("hide_visual") and self.vc.available()

    @staticmethod
    def _select(c, key):
        i = c.findData(key)
        if i >= 0:
            c.setCurrentIndex(i)

    def refresh(self):
        try:
            hdr_on = display.hdr_supported() and display.hdr()
        except display.DisplayError:
            hdr_on = False
        self.label.setVisible(hdr_on)
        for w in self.table_w:
            w.setVisible(not hdr_on and (w is not self.gamut_cell or self.gamut.count() > 1))
        self.dim_box.setVisible(not hdr_on and self.vc.dimming_supported())
        if self.combo.count() == 0:
            return
        v, t, g = self.vc.state()
        dim = self.vc.dimming()
        for c in (self.combo, self.temp, self.gamut):
            c.blockSignals(True)
        self._select(self.combo, v)
        self._select(self.temp, t)
        self._select(self.gamut, g)
        for c in (self.combo, self.temp, self.gamut):
            c.blockSignals(False)
        self.dim_slider.blockSignals(True)
        self.dim_slider.setValue(dim)
        self.dim_slider.blockSignals(False)
        self._dim_label(dim)
        self.visualise_disabled(v)

    def visualise_disabled(self, v):
        """VisualiseDisabled: Disabled switches everything off; Vivid is always native gamut; Eyecare sets its own
        warmth."""
        name = self.vc.visual_modes().get(v)
        self.temp.setEnabled(name not in ("Disabled", "Eyecare"))
        self.gamut.setEnabled(name not in ("Disabled", "Vivid"))
        self.dim_slider.setEnabled(name != "Disabled")

    def set_visual(self, _i=None):
        v, t = self.combo.currentData(), self.temp.currentData()
        if v is None or t is None:
            return
        self.visualise_disabled(v)
        try:
            self.vc.set_visual(int(v), int(t))
        except Exception as e:  # noqa: BLE001
            self.win.err("Changing visual mode", e)

    def set_gamut(self, _i=None):
        g = self.gamut.currentData()
        if g is None:
            return
        try:
            self.vc.set_gamut(int(g))
        except Exception as e:  # noqa: BLE001
            self.win.err("Changing gamut", e)

    def set_dimming(self):
        v = int(self.dim_slider.value())
        self._dim_label(v)
        if v == self.vc.dimming():
            return
        try:
            self.vc.set_dimming(v)
        except Exception as e:  # noqa: BLE001
            self.win.err("Changing flicker-free dimming", e)
