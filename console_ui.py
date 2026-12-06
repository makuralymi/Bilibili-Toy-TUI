"""Btoy terminal rendering and keyboard navigation."""
import curses
import os
import random
import time
import unicodedata


def ink(text):
    return sum(0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)


def put(win, y, x, text, style=0, limit=None):
    h, w = win.getmaxyx()
    if not 0 <= y < h or not 0 <= x < w:
        return
    width = min(w - x - 1, limit if limit is not None else w)
    used = 0
    line = []
    for char in text:
        used += ink(char)
        if used > width:
            break
        line.append(char)
    win.addstr(y, x, "".join(line), style)


def theme():
    try:
        curses.curs_set(0)
    except curses.error:
        pass
    if not curses.has_colors() or 'NO_COLOR' in os.environ:
        return (curses.A_BOLD, curses.A_NORMAL, curses.A_DIM, curses.A_REVERSE)
    curses.start_color()
    try:
        curses.use_default_colors()
        bg = -1
    except curses.error:
        bg = curses.COLOR_BLACK
    colors = (211, 81, 245, 24) if curses.COLORS >= 256 else (5, 6, 7, 4)
    for i, fg in enumerate(colors[:3], 1):
        curses.init_pair(i, fg, bg)
    curses.init_pair(4, curses.COLOR_WHITE, colors[3])
    return tuple(curses.color_pair(i) for i in range(1, 5))


def tv_pixels():
    points = set()

    def stroke(vertices, radius):
        for (x, y), (u, v) in zip(vertices, vertices[1:]):
            steps = max(abs(u-x), abs(v-y))
            for i in range(steps+1):
                cx, cy = round(x+(u-x)*i/steps), round(y+(v-y)*i/steps)
                for dx in range(-radius, radius+1):
                    for dy in range(-radius, radius+1):
                        if dx*dx+dy*dy <= radius*radius:
                            points.add((cx+dx, cy+dy))
    stroke([(17,2),(25,9)],1)
    stroke([(43,2),(35,9)],1)
    stroke([(8,11),(52,11),(56,15),(56,37),(52,41),(8,41),(4,37),(4,15),(8,11)],2)
    stroke([(14,42),(14,45)],2)
    stroke([(46,42),(46,45)],2)
    stroke([(15,24),(22,21)],1)
    stroke([(38,21),(45,24)],1)
    stroke([(25,30),(28,33),(31,30),(34,33),(37,30)],1)
    return sorted(points)


DOTS = ((1,8),(2,16),(4,32),(64,128))


def splash(win):
    pink, cyan, muted, _ = theme()
    rand = random.Random(2233)
    particles = [(x,y,rand.uniform(-1,1),rand.uniform(-1,1)) for x,y in tv_pixels()]
    start = time.monotonic()
    win.timeout(32)
    while True:
        elapsed = time.monotonic()-start
        if elapsed >= 1.75:
            return
        h,w = win.getmaxyx()
        if h < 9 or w < 26:
            return
        scale = min(1, (w-3)/32, (h-5)/12)
        left, top = (w*2-60*scale)/2, (h*4-48*scale)/2-5
        drift = (1-min(1,elapsed/1.18))**2
        cells = {}
        for x,y,dx,dy in particles:
            px = round(left+x*scale+dx*w*1.3*drift)
            py = round(top+y*scale+dy*h*2.4*drift)
            cell = (py//4,px//2)
            cells[cell] = cells.get(cell,0) | DOTS[py%4][px%2]
        win.erase()
        for (row,col),mask in cells.items():
            put(win,row,col,chr(0x2800+mask),cyan if drift>.015 and (row+col)%3==0 else pink)
        title_y = int((top+48*scale)/4)+1
        put(win,title_y,(w-14)//2,"bilibili · Toy",pink|curses.A_BOLD)
        put(win,h-1,max(0,(w-10)//2),"按任意键跳过",muted)
        win.refresh()
        key = win.getch()
        if key not in (-1,curses.KEY_RESIZE):
            return


def menu(win, title, items, groups=None, version="", state=None):
    win.timeout(-1)  # Menus wait for a key after the splash's timed reads.
    pink, cyan, muted, selected = theme()
    groups = groups or {}
    tabs = ["全部", *dict.fromkeys(groups.values())] if groups else []
    tab, index, query = state or (0,0,"")
    while True:
        h,w = win.getmaxyx()
        visible = [s for s in items if (not tab or groups.get(s)==tabs[tab])
                   and all(word in s.casefold() for word in query.casefold().split())]
        index = min(max(0,index),max(0,len(visible)-1))
        win.erase()
        roomy = bool(tabs) and w >= 74 and h >= 6 + 2*len(tabs)
        x = 23 if roomy else 2
        put(win,0,1," ▞ bilibili ",pink|curses.A_BOLD)
        put(win,0,14,title,curses.A_BOLD)
        if w > 58:
            put(win,0,w-ink(version)-2,version,muted)
        put(win,1,0,"─"*w,muted)
        if roomy:
            put(win,3,2,"工作区",muted)
            for i,name in enumerate(tabs):
                put(win,5+i*2,2,("▌ " if i==tab else "  ")+name,cyan|curses.A_BOLD if i==tab else muted)
            for y in range(2,h-2):
                put(win,y,20,"│",muted)
        label = tabs[tab] if tabs else title
        put(win,2,x,f"{label}  /  {len(visible)}",cyan)
        put(win,3,x,"⌕  "+(query or "输入关键词筛选"),curses.A_BOLD if query else muted)
        detail = roomy and w >= 112 and visible and "  " in visible[index].strip()
        right = w-32 if detail else w
        if detail:
            command, description = visible[index].strip().split("  ",1)
            for y in range(2,h-2):
                put(win,y,right,"│",muted)
            put(win,3,right+3,groups[visible[index]],cyan)
            put(win,5,right+3,command,pink|curses.A_BOLD)
            row = 7
            line = ""
            for char in description.strip():
                if ink(line+char) > 25:
                    put(win,row,right+3,line)
                    row += 1
                    line = ""
                line += char
            put(win,row,right+3,line)
        height = max(1,h-7)
        first = max(0,index-height+1)
        for i,s in enumerate(visible[first:first+height],first):
            row = 5+i-first
            style = selected|curses.A_BOLD if i==index else 0
            if i==index:
                put(win,row,x," "*w,style,right-x-1)
            put(win,row,x,(" › " if i==index else "   ")+s,style,right-x-1)
        if not visible:
            put(win,5,x,"无匹配项",muted)
        hint = ("Tab 切换分区   " if tabs else "")+"↑↓ 选择   Enter 打开   Esc 返回"
        put(win,h-1,1,hint,muted)
        win.refresh()
        key = win.get_wch()
        if key == '\x1b':
            return None
        if key in ('\n','\r',curses.KEY_ENTER) and visible:
            if state is not None:
                state[:] = [tab,index,query]
            return visible[index]
        if key in (curses.KEY_UP,curses.KEY_DOWN,curses.KEY_NPAGE,curses.KEY_PPAGE):
            index += {curses.KEY_UP:-1,curses.KEY_DOWN:1,curses.KEY_NPAGE:height,curses.KEY_PPAGE:-height}[key]
        elif tabs and key in ('\t',curses.KEY_RIGHT,curses.KEY_LEFT,curses.KEY_BTAB):
            tab = (tab + (-1 if key in (curses.KEY_LEFT,curses.KEY_BTAB) else 1)) % len(tabs)
            index,query = 0,""
        elif key in ('\b','\x7f',curses.KEY_BACKSPACE):
            query,index = query[:-1],0
        elif isinstance(key,str) and key.isprintable():
            query,index = query+key,0


def pick(title, labels, **kwargs):
    return curses.wrapper(menu,title,list(labels),**kwargs)
