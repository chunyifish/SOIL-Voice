from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

out=Path('docs/soil-voice-cards')
out.mkdir(parents=True,exist_ok=True)
regular='C:/Windows/Fonts/msjh.ttc'
bold='C:/Windows/Fonts/msjhbd.ttc'
def f(size,heavy=False): return ImageFont.truetype(bold if heavy else regular,size)
cards=[
 ('01_老師設定.png','老師操作','開始前先設定麥克風','開啟 SOIL-Voice.exe 或 SOIL-Voice-Cloud.exe。', [('A','選擇麥克風','選教室使用的麥克風，或沿用系統預設。'),('B','選擇字幕語言','選擇教室螢幕要顯示的翻譯語言。'),('C','輸入 Gemini API 金鑰','貼上自己的金鑰；需要下次沿用時，再勾選記住。')], '課堂用語可選填人名、課程術語或慣用譯法。'),
 ('02_開始翻譯.png','老師操作','開始翻譯，看教室字幕','設定完成後，按「開始翻譯」，等連線成功再開講。',[('A','開始翻譯','連線成功後，設定視窗會縮到工作列。'),('B','看底部字幕','開始說話後，螢幕下方會顯示所選語言。'),('C','切換字幕語言','使用字幕旁的語言選單，或回到設定視窗切換。')], '可選擇潤飾繁中字幕；手機播放原本的即時譯音。'),
 ('03_開放手機掃碼.png','老師操作','開放手機掃碼加入','課前即可按「開啟手機口譯」，等待 QR Code 出現。',[('A','顯示 QR Code','將當堂產生的 QR Code 投影給學生掃描。'),('B','也可分享連結','按「複製連結」，提供給當堂學生。'),('C','準備開始','學生可先選語言；老師開始翻譯後沿用同一連結。')], '雲端版請先填入自己的教室網址與教師密碼。'),
 ('04_學生選語言及收聽.png','學生操作','選自己的語言，開始收聽','掃描老師提供的 QR Code 後，在手機頁面選擇語言。',[('A','選擇字幕與口譯語言','支援繁中、英文、日文、越南文及泰文。'),('B','開始收聽','戴上耳機，再按「開始收聽」，並保持頁面開啟。'),('C','切換語言','字幕與譯音會一起切換；只看字幕可不開啟收聽。')], '不同語言可能各自啟用翻譯串流，增加 API 用量。'),
 ('05_停止翻譯及重新連線.png','老師與學生','結束授課，或重新連線','老師可結束翻譯或關閉手機連結；學生可在斷線後重連。',[('A','結束整堂翻譯','從工作列回到設定視窗，按「停止」。'),('B','只關閉學生入口','按「關閉手機口譯」。'),('C','學生重新連線','若老師仍在翻譯，按手機上的「重新連線」。')], '如果原連結已關閉，請掃描老師新開啟的 QR Code。')]
for index,(name,role,title,desc,steps,note) in enumerate(cards,1):
 im=Image.new('RGB',(1080,1440),'#f5f8f6'); d=ImageDraw.Draw(im)
 d.text((60,55),f'SOIL Voice  |  {role}',font=f(27,True),fill='#0b7065')
 d.text((965,55),f'{index} / 5',font=f(25),fill='#345d56')
 d.text((60,116),title,font=f(50,True),fill='#182f2c')
 d.text((60,202),desc,font=f(25),fill='#31514b')
 d.rounded_rectangle((60,285,1020,490),radius=18,fill='#e4f1eb',outline='#c2d8cf',width=2)
 d.text((95,325),'SOIL Voice',font=f(39,True),fill='#096e62')
 d.text((95,390),'即時多語字幕與手機口譯',font=f(28),fill='#31514b')
 d.rounded_rectangle((740,365,965,425),radius=10,fill='#0b766b')
 label=['設定麥克風','開始翻譯','開啟手機口譯','選擇語言','重新連線'][index-1]
 bbox=d.textbbox((0,0),label,font=f(21,True)); d.text((852-(bbox[2]-bbox[0])/2,382),label,font=f(21,True),fill='white')
 for i,(letter,heading,body) in enumerate(steps):
  y=535+i*175
  d.rounded_rectangle((60,y,1020,y+150),radius=15,fill='white',outline='#c7dad2',width=2)
  d.ellipse((82,y+28,130,y+76),fill='#087568'); d.text((96,y+31),letter,font=f(25,True),fill='white')
  d.text((152,y+22),heading,font=f(29,True),fill='#182f2c')
  d.text((152,y+82),body,font=f(23),fill='#31514b')
 d.rectangle((60,1100,1020,1195),fill='#e4f1eb'); d.rectangle((60,1100,66,1195),fill='#087568')
 d.text((84,1132),note,font=f(22),fill='#234b43')
 d.line((60,1350,1020,1350),fill='#c7dad2',width=2)
 d.text((60,1373),'SOIL Voice 操作示意｜介面依本機版或雲端版略有不同',font=f(20),fill='#55766d')
 im.save(out/name,optimize=True)
