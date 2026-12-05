import pygame


class ChannelStatusMixin:
    def draw_channel_row(self, rect, label, state, selected, age=""):
        self.rect(rect, self.palette.accent if selected else self.palette.black, self.palette.edge)
        color = {'online': (40,210,90), 'offline': (235,65,65), 'checking': self.palette.warning, 'unknown': self.palette.muted}[state]
        pygame.draw.circle(self.screen, self.palette.black, (rect.x+13, rect.centery), 6)
        pygame.draw.circle(self.screen, color, (rect.x+13, rect.centery), 4)
        status = self.tr('history_'+state)
        if age:
            status += ' ' + age
        fg = self.palette.black if selected else self.palette.text
        width = self.small.size(status)[0]
        self.txt(status, rect.right-width-8, rect.y+6, fg, self.small)
        self.txt(label, rect.x+25, rect.y+6, fg, self.small, max(0, rect.width-width-45))
