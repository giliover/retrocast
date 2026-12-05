"""Keyboard modal; only the visible page is probed or rendered."""
import pygame as pg
from ...pagination import Paginator
from ...subscriptions import PLATFORMS, Subscriptions


class SubscriptionsMixin:
    def init_subscriptions(self):
        self.subscriptions = Subscriptions()
        self.subscriptions_open = False
        self.subscription_tab = 0
        self.subscription_page = Paginator(page_size=8)
        self.subscription_index = 0
        self.subscription_editing = False
        self.subscription_draft = ''
        self.subscription_notice = ''

    @property
    def subscription_platform(self):
        return PLATFORMS[self.subscription_tab]

    def subscription_rows(self):
        return self.subscriptions.rows(self.subscription_platform)

    def resize_subscriptions(self):
        height = min(460, self.screen.get_height()-24)
        self.subscription_page.page_size = max(1, min(8, (height-180)//32))
        self.subscription_page.page = self.subscription_index//self.subscription_page.page_size

    def request_subscriptions(self, force=False):
        self.history_status.cancel_queued()
        self.history_status.request(self.subscription_page.view(self.subscription_rows()), force=force)

    def open_subscriptions(self):
        self.subscriptions_open = True
        self.subscription_notice = ''
        self.resize_subscriptions()
        self.request_subscriptions()

    def close_subscriptions(self):
        self.subscriptions_open = False
        self.subscription_editing = False
        self.history_status.cancel_queued()

    def handle_subscriptions(self, event):
        key = event.key
        if self.subscription_editing:
            if key == pg.K_ESCAPE:
                self.subscription_editing = False
            elif key == pg.K_RETURN:
                try:
                    added = self.subscriptions.add(self.subscription_platform, self.subscription_draft)
                    self.subscription_notice = 'subscription_added' if added else 'subscription_duplicate'
                    self.subscription_editing = False
                    if added:
                        self.subscription_index = len(self.subscription_rows())-1
                        self.resize_subscriptions()
                        self.request_subscriptions()
                except ValueError:
                    self.subscription_notice = 'subscription_invalid'
                except OSError:
                    self.subscription_notice = 'subscription_save_error'
            else:
                self.edit_field(event, 'subscription_draft', 31)
            return
        rows = self.subscription_rows()
        size = self.subscription_page.page_size
        old_page = self.subscription_page.page
        if key in (pg.K_ESCAPE, pg.K_b):
            self.close_subscriptions()
        elif key in (pg.K_TAB, pg.K_LEFT, pg.K_RIGHT):
            self.subscription_tab = 1-self.subscription_tab
            self.subscription_index = 0
            self.subscription_page.reset()
            self.subscription_notice = ''
            self.request_subscriptions()
        elif key == pg.K_a:
            self.subscription_draft = ''
            self.field_cursor('subscription_draft').reset('')
            self.subscription_editing = True
            self.subscription_notice = ''
        elif key == pg.K_r:
            self.request_subscriptions(force=True)
        elif key == pg.K_DELETE and rows:
            try:
                self.subscriptions.remove(self.subscription_platform, rows[self.subscription_index])
                self.subscription_index = min(self.subscription_index, max(0, len(self.subscription_rows())-1))
                self.resize_subscriptions()
                self.subscription_notice = 'subscription_removed'
                self.history_status.prune(self.is_tracked_channel)
                self.request_subscriptions()
            except OSError:
                self.subscription_notice = 'subscription_save_error'
        elif key == pg.K_RETURN and rows:
            self.url = rows[self.subscription_index]
            self.field_cursor('url').reset(self.url)
            self.close_subscriptions()
            self.url_active = True
            self.show_suggestions = False
        elif key in (pg.K_UP, pg.K_DOWN, pg.K_PAGEUP, pg.K_PAGEDOWN, pg.K_HOME, pg.K_END) and rows:
            step = {pg.K_UP:-1, pg.K_DOWN:1, pg.K_PAGEUP:-size, pg.K_PAGEDOWN:size, pg.K_HOME:-len(rows), pg.K_END:len(rows)}[key]
            self.subscription_index = max(0, min(len(rows)-1, self.subscription_index+step))
            self.subscription_page.page = self.subscription_index//size
            if old_page != self.subscription_page.page:
                self.request_subscriptions()

    def draw_subscriptions(self):
        w,h = self.screen.get_size()
        width,height = max(1,min(720,w-24)),max(1,min(460,h-24))
        box = pg.Rect((w-width)//2,(h-height)//2,width,height)
        overlay = pg.Surface((w,h),pg.SRCALPHA)
        overlay.fill((*self.palette.black,185)); self.screen.blit(overlay,(0,0))
        self.rect(box,self.palette.panel,self.palette.accent)
        self.txt(self.tr('subscriptions'),box.x+16,box.y+12,self.palette.accent,self.large,maxwidth=width-32)
        for i, name in enumerate(('Twitch','YouTube')):
            tab = pg.Rect(box.x+16+i*(width-32)//2,box.y+44,(width-36)//2,28)
            active = i == self.subscription_tab
            self.rect(tab,self.palette.accent if active else self.palette.black)
            self.txt(name,tab.x+10,tab.y+6,self.palette.black if active else self.palette.text,self.small,maxwidth=tab.width-20)
        field = pg.Rect(box.x+16,box.y+78,width-32,30)
        if self.subscription_editing:
            self.draw_text_input(field,self.subscription_draft,self.field_cursor('subscription_draft'),True,prefix='@')
        else:
            self.txt('[A] '+self.tr('subscription_add')+'   [R] '+self.tr('subscription_refresh'),field.x,field.y+6,self.palette.muted,self.small,maxwidth=field.width)
        rows = self.subscription_rows()
        if not rows:
            self.txt(self.tr('subscription_empty'),box.x+16,box.y+118,self.palette.muted,self.small,maxwidth=width-32)
        for i,url in enumerate(self.subscription_page.view(rows)):
            absolute = self.subscription_page.page*self.subscription_page.page_size+i
            rect = pg.Rect(box.x+16,box.y+112+i*32,width-32,30)
            self.draw_channel_row(rect,self.subscriptions.nick(self.subscription_platform,url),self.history_status.state(url),absolute==self.subscription_index)
        if self.subscription_notice:
            self.txt(self.tr(self.subscription_notice),box.x+16,box.bottom-62,self.palette.warning,self.small,maxwidth=width-32)
        hint = '[ENTER] '+self.tr('saved')+'  [ESC] '+self.tr('close') if self.subscription_editing else '[TAB] Twitch/YouTube  [↑/↓] [PgUp/PgDn] '+self.subscription_page.label(len(rows))
        self.txt(hint,box.x+16,box.bottom-42,self.palette.accent,self.small,maxwidth=width-32)
        if not self.subscription_editing:
            self.txt('[ENTER] '+self.tr('open')+'  [DEL] '+self.tr('subscription_remove')+'  [B/ESC] '+self.tr('close'),box.x+16,box.bottom-22,self.palette.accent,self.small,maxwidth=width-32)
