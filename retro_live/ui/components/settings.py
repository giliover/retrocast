"""Localized keyboard hints in a bounded responsive grid."""
from math import ceil

OPTION_COUNT = 16


def settings_columns(width):
    return max(1, min(4, (width - 64) // 310))


class SettingsMixin:
    def settings_height(self, width):
        return 14 + 20 * ceil(OPTION_COUNT / settings_columns(width))

    def draw_settings(self, width, bottom):
        c = self.session.config
        t = self.tr
        strict = c.priority == 'subtitle'
        state = t('paused' if self.session.video.paused else 'playing')
        options = (
            state,
            f"[{t('space')}] {t('pause_resume')}",
            f"[C] {t('sub_on' if self.subtitle else 'sub_off')}",
            f"[↑/↓] {t('volume')} {round(self.volume*100)}%",
            f"[F] {t('fullscreen')}",
            f"[M] {t('unmute' if self.audio_muted else 'mute')}",
            f"[L] {t('speech')}: {t('auto') if c.language == 'auto' else c.language.upper()}",
            f"[T] {t('theme')}: {t(self.preferences.theme)}",
            f"[I] {t('ui_lang')}: {self.preferences.language.upper()}",
            f"[Q] {t('quality')}: {c.quality.upper()}",
            f"[P] {t(c.priority)}",
            f"[V] FPS: {c.fps_limit or t('auto')}",
            f"[N] {t('model')}: {c.model.upper()}",
            f"[-/=] {t('buffer')}: {c.delay}s",
            f"[R] {t('retries')}: {c.whisper_retries if strict else 0}",
            f"[,/.] {t('timeout')}: {c.whisper_timeout if strict else 0:.1f}s" + ('' if strict else f" ({t('off')})"),
        )
        columns = settings_columns(width)
        cell = max(1, (width - 64) // columns)
        for index, option in enumerate(options):
            row, col = divmod(index, columns)
            self.txt(option, 32 + col * cell, bottom + 7 + row * 20,
                     self.palette.accent if index < 9 else self.palette.text,
                     self.tiny, maxwidth=max(1, cell - 10))
