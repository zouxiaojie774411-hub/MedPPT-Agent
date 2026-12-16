"""Local desktop interface. Start with python app.py."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
from queue import Queue, Empty
from threading import Thread
from report import check, demo


def worker(out, args):
    try:
        out.put(check(*args))
    except ValueError as exc:
        out.put(('请检查输入', str(exc)))
    except Exception:
        out.put(('读取失败', '请确认本地文件存在且可读取。'))


def main():
    root = tk.Tk()
    root.title('MedPPT-Agent  ·  离线资料检查')
    root.geometry('830x610')
    root.minsize(620, 450)
    ink, teal, pale = '#183549', '#00685E', '#F1F6F8'
    root.configure(bg=pale)
    font = 'Microsoft YaHei UI' if root.tk.call('tk','windowingsystem')=='win32' else 'TkDefaultFont'
    root.option_add('*Font', (font, 10))
    style = ttk.Style()
    style.theme_use('clam')
    style.configure('TButton', padding=(12,8), font=(font,10), foreground=ink, background='white')
    style.configure('Action.TButton', foreground='white', background=teal)
    style.map('Action.TButton', background=[('active','#00534C'),('disabled','#779590')])
    mode, source, value = tk.StringVar(value='images'), tk.StringVar(), tk.StringVar(value='10')
    out = Queue()
    frame = tk.Frame(root,bg=pale)
    frame.pack(fill='both', expand=True, padx=24, pady=18)
    frame.columnconfigure(0,weight=1)
    frame.rowconfigure(5,weight=1)
    tk.Label(frame,text='MedPPT  /  资料检查',font=(font,18,'bold'),fg=ink,bg=pale).grid(row=0,column=0,sticky='w')
    bar = tk.Frame(frame,bg=pale)
    bar.grid(row=1,column=0,sticky='ew',pady=12)
    controls = []

    def show(title, text):
        heading.config(text=title,fg='#A04114' if title in ('页数不符','请检查输入','读取失败') else teal)
        body.config(state='normal')
        body.delete('1.0','end')
        body.insert('1.0',text)
        body.config(state='disabled')
        save.config(state='normal' if text and title not in ('请检查输入','读取失败') else 'disabled')

    def clear(*_):
        show('等待检查','')

    def switch():
        photos = mode.get()=='images'
        source.set('')
        value.set('10' if photos else '')
        pick.config(text='选择图片文件夹' if photos else '选择 PPTX 文件')
        label.config(text='每批张数' if photos else '要求页数（可留空）')

    def choose():
        path = (filedialog.askdirectory(parent=root) if mode.get()=='images' else
                filedialog.askopenfilename(parent=root,filetypes=[('PowerPoint','*.pptx')]))
        if path:
            source.set(path)

    def export():
        path = filedialog.asksaveasfilename(parent=root, defaultextension='.txt',filetypes=[('文本','*.txt')],initialfile='MedPPT-report.txt')
        if path:
            if not path.lower().endswith('.txt'):
                messagebox.showwarning('保存报告','请使用 .txt 后缀。')
                return
            try:
                with open(path,'x',encoding='utf-8-sig') as file:
                    file.write(heading.cget('text')+'\n\n'+body.get('1.0','end-1c'))
            except FileExistsError:
                messagebox.showwarning('换个名称','不会覆盖已有文件，请换一个文件名。')
            except OSError:
                messagebox.showerror('保存失败','请换一个有写入权限的位置。')
            else:
                messagebox.showinfo('保存完成','已保存本地文本报告。')

    def poll():
        try:
            result = out.get_nowait()
        except Empty:
            root.after(100,poll)
            return
        for item in controls:
            item.config(state='normal')
        show(*result)

    def run():
        args = mode.get(), source.get(), value.get()
        show('正在本地检查…','')
        for item in controls:
            item.config(state='disabled')
        Thread(target=worker,args=(out,args),daemon=True).start()
        root.after(100,poll)

    for key, title in [('images','图片分批与去重'),('pptx','PPTX 页数核对')]:
        btn = tk.Radiobutton(bar,text=title,variable=mode,value=key,command=switch,bg=pale,fg=ink,activebackground=pale)
        btn.pack(side='left',padx=(0,14))
        controls.append(btn)
    example = ttk.Button(bar,text='查看分批示例',command=lambda: show(*demo()))
    example.pack(side='right')
    line = tk.Frame(frame,bg=pale)
    line.grid(row=2,column=0,sticky='ew')
    pick = ttk.Button(line,command=choose)
    pick.pack(side='right',padx=(10,0))
    entry = ttk.Entry(line,textvariable=source,state='readonly')
    entry.pack(side='left',fill='x',expand=True,ipady=5)
    settings = tk.Frame(frame,bg=pale)
    settings.grid(row=3,column=0,sticky='ew',pady=12)
    label = tk.Label(settings,bg=pale,fg=ink)
    label.pack(side='left')
    number = ttk.Entry(settings,width=9,textvariable=value)
    number.pack(side='left',padx=8,ipady=4)
    action = ttk.Button(settings,text='开始检查',style='Action.TButton',command=run)
    action.pack(side='right')
    controls.extend([example,pick,number,action])
    heading = tk.Label(frame,bg=pale,font=(font,11,'bold'))
    heading.grid(row=4,column=0,sticky='w',pady=(0,6))
    body = ScrolledText(frame,wrap='word',width=40,height=8,padx=14,pady=10,relief='flat',fg=ink,bg='white')
    body.grid(row=5,column=0,sticky='nsew')
    footer = tk.Frame(frame,bg=pale)
    footer.grid(row=6,column=0,sticky='ew',pady=(12,0))
    tk.Label(footer,text='仅在本地读取  ·  报告包含文件名，请勿公开敏感信息',fg='#465D6C',bg=pale).pack(side='left')
    save = ttk.Button(footer,text='导出 TXT 报告',command=export)
    save.pack(side='right')
    for var in (value,source):
        var.trace_add('write',clear)
    switch()
    root.mainloop()


if __name__=='__main__':
    main()
