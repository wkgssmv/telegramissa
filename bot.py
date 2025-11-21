#python3.6#
# coding = utf-8
import csv
import asyncio
import telepot
import telepot.aio
from telepot.namedtuple import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, ForceReply
from threading import Thread
import time as ttime
from datetime import datetime, date, time
import fdb
import logging
import numpy as np
import sys
import logging


#Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s:%(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

#подключение к базе
con = fdb.connect(database='C:\SKD\Bases\SCD17K.FDB', user='sysdba', password='masterke', charset='UTF8') #Подключение к локальной БД PERCO S-20 Версия БД-2.9.6.6

    # Варианты подключения
#con = fdb.connect(host='localhost', database='C:\DB\SCD17K.FDB', user='SCD17_CLIENT', password='masterpass*', charset='utf-8') #Локальная база 
    #con = fdb.connect(dsn = '127.0.0.1:C:\DB\SCD17K.FDB', user='sysdba', password='masterkey', charset='utf-8') #Сетевая база

cur = con.cursor()
dictvariable = {} #словарь для хранения последних ID_REG
try:
    dictvariable = np.load('my_file.npy').item()
except:
    logging.error('Ошибка при чтении словаря my_file.npy')



chat_admin = "" #12345678 # ID Телеграм админа. ЗАМЕНИТЕ НА СВОЙ


#Функция обработки ошибок отправки сообщения в телеграм
def telegramm_eer(errtext,idclient,fio):
    if "Forbidden: bot was blocked by the user', 403" in str(errtext):
        print('Бот заблокирован пользователем или неправильный ID - ', idclient)
        logging.info("Ошибка - %s ,ID  - %s, ФИО - %s " %(errtext,idclient,fio))
        blokedlisttelegramid.append(idclient)
        try:
            botsend.sendMessage(chat_admin, 'Бот заблокирован пользователем или неправильный ID - %s, ФИО - %s ' % (str(idclient), str(fio)))
            botsend.sendMessage(chat_admin, 'Бот заблокирован пользователем или неправильный ID')
        except Exception as e:
            logging.info("Ошибка отправки сообщения админу из def telegramm_eer ,ID  - %s " %(chat_admin))
    elif "Bad Request: chat not found', 400" in str(errtext):
        print('Неверный ID - ', idclient)
        logging.info("Ошибка - %s ,ID  - %s, ФИО - %s " %(errtext,idclient,fio))
        blokedlisttelegramid.append(idclient)
        try:
            botsend.sendMessage(chat_admin, 'chat not found, 400 ID - %s, ФИО - %s ' % (str(idclient), str(fio)))
            botsend.sendMessage(chat_admin, 'chat not found, 400 ')
        except Exception as e:
            logging.info("Ошибка отправки сообщения админу из def telegramm_eer ,ID  - %s " %(chat_admin))
    elif "HTTPSConnectionPool(host=" in str(errtext):
        print('Нет соединения с интернетом')
        logging.info("Ошибка - %s ,Нет соединения с интернетом " %(errtext))
    else:
        print(errtext)
    print(blokedlisttelegramid)


#Автонастройки
def setting():
    global listtelegramiduser #Создание списка зарегистрированных telegramid пользователей
    global listtelegramidsholl  #Создание списка зарегистрированных telegramid кураторов и воспитателей
    global listtelegramidadmin  #Создание списка зарегистрированных telegramid админов
    global rezquerytelegramid #Список всех telegramid
    global blokedlisttelegramid #Список всех telegramid
    listtelegramiduser = [5265588804, 7754589067, 1104783497, 555085826, 1067196431, 1145270961, 922877481, 6256865017, 852076330, 1030898269, 986374322, 5831351022, 670163119, 6554081282, 1114160503, 5996668787, 1084666335, 757367031, 1153568544, 6167474693]
    listtelegramidsholl = [2068638912, 1153000704, 955636787, 6798223728, 1123641155, 1037516078, 5921767524, 1139078848, 765882422, 674311882, 1000824484, 793264717, 1095176454, 916145250, 849558162, 6257218120, 766600461, 7293605075, 110303066, 1056733198]
    listtelegramidadmin = [5357443770, 698236088]
    rezquerytelegramid = sqlquerytelegramid()
    rezqueryaccess =  [x[0] for x in sqlqueryaccess()]
    blokedlisttelegramid = []
    #print('rezqueryaccess', rezqueryaccess)
    if rezquerytelegramid is None:
        #print("!!!!!!!Настройки не применены")
        logging.error("def setting() rezquerytelegramid is None - Настройки не применены")
    else:
        for rowT in rezquerytelegramid:
            if (rowT[1] not in rezqueryaccess) and (rowT[3] not in listtelegramiduser):
                listtelegramiduser.append(rowT[3])
            if (rowT[1] in rezqueryaccess) and (rowT[3] not in listtelegramidsholl):
                listtelegramidsholl.append(rowT[3])

        print("***настройки обновлены: ", datetime.strftime(datetime.now(),"%Y.%m.%d %H:%M:%S"))
        #print('***количество телеграм адресов - %s, количество записей в rezquerytelegramid - %s; ' % (len(listtelegramid), len(rezquerytelegramid)))
        logging.info("Настройки обновлены, количество телеграм адресов пользователей - %s, количество кураторов - %s, количество админов - %s;" % (len(listtelegramiduser), len(listtelegramidsholl), len(listtelegramidadmin)))

#SQL запрос для настроек id telegram
def sqlquerytelegramid():
    try:
        #ВСТАВЬТЕ СВОИ ТАБЛИЦЫ, ЕСЛИ У ВАС ДРУГАЯ БД
        cur.execute("select STAFF_SMS_PHONES.ID_STAFF_SMS_PHONES, STAFF_SMS_PHONES.STAFF_ID, STAFF_SMS_PHONES.IS_ACTIVE, (STAFF_SMS_PHONES.COUNTRY_CODE || STAFF_SMS_PHONES.REGION_CODE || STAFF_SMS_PHONES.PHONE_NUMBER) as TELEGRAMID,(STAFF.LAST_NAME ||' '|| STAFF.FIRST_NAME) as FIO from STAFF_SMS_PHONES, STAFF where STAFF_SMS_PHONES.STAFF_ID = STAFF.ID_STAFF ORDER BY STAFF_SMS_PHONES.ID_STAFF_SMS_PHONES DESC ")
    except:
        print('!!!!!!!Ошибка в запросе sqlquerytelegramid')
        logging.error('Ошибка в запросе sqlquerytelegramid')
    else:
        return (cur.fetchall())

#SQL запрос для настроек доступа
def sqlqueryaccess():
    try:
        # ВСТАВЬТЕ СВОИ ТАБЛИЦЫ, ЕСЛИ У ВАС ДРУГАЯ БД
        cur.execute("select SUBDIV_REF.ID_REF from SUBDIV_REF where SUBDIV_REF.DISPLAY_NAME = 'Куратор' or SUBDIV_REF.DISPLAY_NAME = 'Учитель'")
        #number = cur.fetchall()
        number = [x[0] for x in cur.fetchall()]
        #print('number', number)
    except:
        logging.error('Ошибка в запросе sqlqueryaccess')
    try:
        # ВСТАВЬТЕ СВОИ ТАБЛИЦЫ, ЕСЛИ У ВАС ДРУГАЯ БД
        cur.execute("select STAFF_REF.STAFF_ID from STAFF_REF where STAFF_REF.SUBDIV_ID IN ('23827','23880')")
        rez = cur.fetchall()
        #print('rez',rez)
    except:
        logging.error('Ошибка в запросе sqlqueryaccess')
        #print('ERROR')

    else:
        return (rez)


#SQL запрос автоматически из функции
def sqlquerydefinfo():
   try:
      Date_today = datetime.now().strftime('%Y-%m-%d')
      #Date_today = datetime.now().strftime('2019-01-28') #Проверочная дата
      #В ЗАПРОСЕ ЕСЛИ УБРАТЬ DESC, ТО ПРОГРАММА ОТПРАВИТ ВСЕМ СООБЩЕНИЯ.
      #ВСТАВЬТЕ СВОИ ТАБЛИЦЫ, ЕСЛИ У ВАС ДРУГАЯ БД
      cur.execute("select REG_EVENTS.ID_REG, REG_EVENTS.DATE_EV, REG_EVENTS.TIME_EV, REG_EVENTS.AREAS_ID, STAFF.ID_STAFF, (STAFF.LAST_NAME ||' '|| STAFF.FIRST_NAME) as FULL_FIO from REG_EVENTS, STAFF where REG_EVENTS.STAFF_ID = STAFF.ID_STAFF and REG_EVENTS.DATE_EV = '" + Date_today + "'  ORDER BY REG_EVENTS.ID_REG DESC ")
   except Exception as e:
       print('!!!!!!!Ошибка в запросе sqlquerydefinfo', e)
       logging.error('Ошибка в запросе sqlquerydefinfo - %s' % (e))
   else:
      return(cur.fetchall()) #вывод


#функция данные с проходной (сегодняшнее число)
async def sqlquerydeffind(perem1):
    botsend = telepot.Bot(TOKEN)
    rezquery = sqlquerydefinfo()
    i = 0
    j = 0
    n = 0
    ii = 0
    jj = 0
    if rezquerytelegramid is not None and rezquery is not None:
        for rowtelegramm in rezquerytelegramid:
            (ID_STAFF_SMS_PHONES, STAFF_ID, IS_ACTIVE, TELEGRAMID, FIO) = tuple(rowtelegramm)
            if (TELEGRAMID == str(perem1)) and (IS_ACTIVE == 1):
                for row in rezquery:
                    (ID_REG, DATE_EV, TIME_EV, AREAS_ID, ID_STAFF, FULL_FIO) = tuple(row)
                    if STAFF_ID == ID_STAFF:
                        date_ev = str(DATE_EV)
                        time_ev = str(TIME_EV)
                        if AREAS_ID > 1:
                            i = i + 1
                            areas = 'вошел(а) в школу '
                        else:
                            j = j + 1
                            areas = 'вышел(а) из школы '
                        try:
                            botsend.sendMessage(perem1, '%s %s %s в %s' % (str(FULL_FIO), areas, date_ev, time_ev))
                            #print('%s %s %s %s в %s' % (str(ID_STAFF), str(FULL_FIO), areas, date_ev, time_ev))
                        except Exception as e:
                            #print("ERROR: ", e)
                            #print('!!!!!!!Сообщение на № %s, ID_REG - %s, ID_STAFF - %s, FULL_FIO - %s вызвало ОШИБКУ' % (str(TELEGRAMID), str(ID_REG), str(ID_STAFF), str(FULL_FIO)))
                            logging.error('async def sqlquerydeffind() - %s' % (e))
                            logging.error('Сообщение на № %s, ID_REG - %s, ID_STAFF - %s, FULL_FIO - %s вызвало ОШИБКУ' % (str(TELEGRAMID), str(ID_REG), str(ID_STAFF), str(FULL_FIO)))

                for row in rezquery:
                    (ID_REG, DATE_EV, TIME_EV, AREAS_ID, ID_STAFF, FULL_FIO) = tuple(row)
                    if STAFF_ID == ID_STAFF:
                        break
                else:
                    n = n + 1
                    try:
                        #print("STAFF_ID - %s, FIO - %s " % (STAFF_ID, FIO))
                        botsend.sendMessage(perem1, '%s %s на проходной школы не отмечен(а)' % (str(FIO), datetime.now().date()))
                    except Exception as e:
                        #print("ERROR: ", e)
                        #print('!!!!!!!Сообщение на № %s, STAFF_ID - %s, %s вызвало ОШИБКУ' % (str(perem1), str(STAFF_ID), str(FIO)))
                        logging.error('async def sqlquerydeffind() - %s' % (e))
                        logging.error('Сообщение на № %s, STAFF_ID - %s, %s вызвало ОШИБКУ' % (str(perem1), str(STAFF_ID), str(FIO)))

        if str(perem1) in listtelegramidsholl:
            try:
                ii = i - j
                if ii < 0:
                    ii = 0
                jj = j + n
                botsend.sendMessage(perem1, 'Итого на данный момент в школе %s учеников, вне школы %s учеников (в т.ч. не отмечавшихся на проходной - %s)' % (ii, jj, n))
            except Exception as e:
                # print("ERROR: ", e)
                # print('!!!!!!!Сообщение на № %s, STAFF_ID - %s, %s вызвало ОШИБКУ' % (str(perem1), str(STAFF_ID), str(FIO)))
                logging.error('async def sqlquerydeffind() - %s' % (e))
                logging.error('Сообщение на № %s, STAFF_ID - %s, %s вызвало ОШИБКУ' % (str(perem1), str(STAFF_ID), str(FIO)))

    else:
        #print("функция данные с проходной (сегодняшнее число) - async def sqlquerydeffind - не сработала")
        logging.error('Функция данные с проходной (сегодняшнее число) - async def sqlquerydeffind - не сработала')
        try:
            botsend.sendMessage(chat_admin, '%s - функция данные с проходной (сегодняшнее число) не сработала' % (datetime.strftime(datetime.now(),"%Y.%m.%d %H:%M:%S")))
        except Exception as e:
            logging.error('async def sqlquerydeffind() - %s' % (e))


#функция отсутствующие
async def sqlquerydefmissing(perem1):
    botsend = telepot.Bot(TOKEN)
    rezquery = sqlquerydefinfo()
    i = 0
    if rezquerytelegramid is not None and rezquery is not None:
        for rowtelegramm in rezquerytelegramid:
            (ID_STAFF_SMS_PHONES, STAFF_ID, IS_ACTIVE, TELEGRAMID, FIO) = tuple(rowtelegramm)
            if (TELEGRAMID == str(perem1)) and (IS_ACTIVE == 1):
                for row in rezquery:
                    (ID_REG, DATE_EV, TIME_EV, AREAS_ID, ID_STAFF, FULL_FIO) = tuple(row)
                    if STAFF_ID == ID_STAFF:
                        break
                else:
                    i = i+1
                    try:
                        #print("STAFF_ID - %s, FIO - %s " % (STAFF_ID, FIO))
                        botsend.sendMessage(perem1, '%s %s на проходной школы не отмечен(а)' % (str(FIO), datetime.now().date()))
                    except Exception as e:
                        #print("ERROR: ", e)
                        #print('!!!!!!!Сообщение на № %s, STAFF_ID - %s, %s вызвало ОШИБКУ' % (str(perem1), str(STAFF_ID), str(FIO)))
                        logging.error('async def sqlquerydefmissing() - %s' % (e))
                        logging.error('Сообщение на № %s, STAFF_ID - %s, %s вызвало ОШИБКУ' % (str(perem1), str(STAFF_ID), str(FIO)))
        try:
            botsend.sendMessage(perem1, 'Количество отсутствующих учеников - %s' % (i))
        except Exception as e:
            # print("ERROR: ", e)
            # print('!!!!!!!Сообщение на № %s, STAFF_ID - %s, %s вызвало ОШИБКУ' % (str(perem1), str(STAFF_ID), str(FIO)))
            logging.error('async def sqlquerydefmissing() - %s' % (e))
            logging.error('Сообщение на № %s, STAFF_ID - %s, %s вызвало ОШИБКУ' % (str(perem1), str(STAFF_ID), str(FIO)))

    else:
        #print("функция данные с проходной (сегодняшнее число) - async def sqlquerydeffind - не сработала")
        logging.error('Функция отсутствующие - async def sqlquerydefmissing - не сработала')
        try:
            botsend.sendMessage(chat_admin, '%s - функция отсутствующие не сработала' % (datetime.strftime(datetime.now(),"%Y.%m.%d %H:%M:%S")))
        except Exception as e:
            logging.error('async def sqlquerydefmissing() - %s' % (e))

#Функция, проверяющая последние вход/выход ученика
def on_kidcontrol():
    botsend = telepot.Bot(TOKEN)
    dalayvariable = 5
    try:
        logging.info('БОТ ЗАПУЩЕН, rezquerytelegramid - %s;' % (len(rezquerytelegramid)))
        botsend.sendMessage(chat_admin, 'БОТ ЗАПУЩЕН - %s ,rezquerytelegramid - %s; ' % (datetime.strftime(datetime.now(),"%Y.%m.%d %H:%M:%S"), len(rezquerytelegramid)))
        print('БОТ ОТПРАВИЛ СМС АДМИНУ')
    except Exception as e:
        telegramm_eer(e,chat_admin)

    while True:
        rezquery = sqlquerydefinfo()
        if rezquerytelegramid is not None and rezquery is not None:
             for row in rezquery:
                (ID_REG, DATE_EV, TIME_EV, AREAS_ID, ID_STAFF, FULL_FIO) = tuple(row)
                for rowtelegramm in rezquerytelegramid:
                    (ID_STAFF_SMS_PHONES, STAFF_ID, IS_ACTIVE, TELEGRAMID, FIO) = tuple(rowtelegramm)
                    if (ID_STAFF == STAFF_ID) and (IS_ACTIVE == 1):
                        if ID_STAFF_SMS_PHONES in dictvariable:
                            if dictvariable[ID_STAFF_SMS_PHONES] < ID_REG:
                                TMP_ID_REG = dictvariable[ID_STAFF_SMS_PHONES]
                                dictvariable[ID_STAFF_SMS_PHONES] = ID_REG
                                date_ev = str(DATE_EV)
                                time_ev = str(TIME_EV)
                                if AREAS_ID > 1:
                                    areas = 'вошел(а) в школу '
                                else:
                                    areas = 'вышел(а) из школы '
                                if TELEGRAMID not in blokedlisttelegramid:
                                    try:
                                        botsend.sendMessage(TELEGRAMID, '%s %s %s в %s' % (str(FULL_FIO), areas, date_ev, time_ev))
                                        print('%s %s %s %s в %s' % (str(ID_STAFF), str(FULL_FIO), areas, date_ev, time_ev))#aman
                                        with open('test3.csv', 'a') as f:
                                            f.writelines('%s %s %s %s в %s \n' % (str(ID_STAFF), str(FULL_FIO), areas, date_ev, time_ev))
                                    except Exception as e:
                                        telegramm_eer(e,TELEGRAMID,str(FULL_FIO))

                        else:
                            dictvariable[ID_STAFF_SMS_PHONES] = ID_REG
                            date_ev = str(DATE_EV)
                            time_ev = str(TIME_EV)
                            if AREAS_ID > 1:
                                areas = 'вошел(а) в школу '
                            else:
                                areas = 'вышел(а) из школы '
                            if TELEGRAMID not in blokedlisttelegramid:
                                try:
                                    botsend.sendMessage(TELEGRAMID, '%s %s %s в %s' % (str(FULL_FIO), areas, date_ev, time_ev))
                                except Exception as e:
                                    telegramm_eer(e,TELEGRAMID,str(FULL_FIO))

        else:
            #print("автофункция не сработала")
            logging.error("функция - def on_kidcontrol() - не сработала")
            try:
                botsend.sendMessage(chat_admin, '%s - автофункция не сработала' % (datetime.strftime(datetime.now(),"%Y.%m.%d %H:%M:%S")))
            except Exception as e:
                logging.error('Ошибка отправки сообщения администратору об ошибке def on_kidcontrol() - %s' % (e))            

        if (datetime.now().minute == 22) and (datetime.now().hour == 22) :
            setting()
            #print('КРУГ,день недели - %s ,задержка - %s ,час: %s ,длина dictvariable - %s; ' % (datetime.weekday(datetime.today()), dalayvariable, nowH, len(dictvariable)))
            try:
                botsend.sendMessage(chat_admin, 'КРУГ, задержка - %s ,дата и время сервера: %s ,длина dictvariable - %s; ' % (dalayvariable, datetime.strftime(datetime.now(),"%Y.%m.%d %H:%M:%S"), len(dictvariable)))
            except Exception as e:
                logging.error('Ошибка отправки сообщения администратору об ошибке def on_kidcontrol() - %s' % (e))
            ttime.sleep(60 - dalayvariable)
            
        ttime.sleep(dalayvariable)
        #print('КРУГ - %s ,день недели - %s ,задержка - %s ,час: %s ,длина dictvariable - %s; ' %(datetime.weekday(datetime.today()),dalayvariable, nowH, len(dictvariable)))
        np.save('my_file.npy', dictvariable)
        #print(dictvariable)


#################################
# тело самого бота
#################################

message_with_inline_keyboard = None

#функция отвечающая за текстовые сообщения и меню бота
async def on_chat_message(msg):
    try:
        content_type, chat_type, chat_id = telepot.glance(msg)
    except:
        #print("telepot.glance(msg)")
        logging.error("telepot.glance(msg)")

#### МЕНЮ администратора #################  #ЗДЕСЬ Я ТЕСТИРУЮ ВСЕ ДЛЯ СЕБЯ. ОСТАВИЛ КАК ЕСТЬ
    if str(chat_id) in listtelegramidadmin:
        if content_type != 'text':
            return
        else:
            ok = 1
        command = msg['text'].lower()
        #print('ID ОТПРАВИТЕЛЯ: %s, СООБЩЕНИЕ: %s, ТИП КОНТЕНТА: %s, ТИП ЧАТА: %s;' % (str(chat_id), command, content_type, chat_type))


        if command == '/start':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='инфо')],
                [dict(text='комманды')],
            ],resize_keyboard=True)
            try:
                await bot.sendMessage(chat_id, 'чем воспользуетесь?', reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))


        elif command == 'главное меню':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='инфо')],
                [dict(text='комманды')],
            ],resize_keyboard=True )
            try:
                await bot.sendMessage(chat_id, 'выберите раздел', reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))

        elif command == u'инфо':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной(сегодняшнее число)')],
                [dict(text='расписание')],
                [dict(text='главное меню')],
            ],resize_keyboard=True)
            try:
                await bot.sendMessage(chat_id, 'выберите объект', reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))

        elif command == u'комманды':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='обновить')],
                [dict(text='главное меню')],
            ],resize_keyboard=True)
            try:
                await bot.sendMessage(chat_id, 'какой раздел необходим?', reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))


        elif command == u'расписание':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной(сегодняшнее число)')],
                [dict(text='расписание')],
                [dict(text='главное меню')]
            ],resize_keyboard=True)
            try:
                f = open('raspisanie.txt')
                w = f.read()
                await bot.sendMessage(chat_id, w, reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))
                try:
                    await bot.sendMessage(chat_id, 'Отсутствует', reply_markup=markup)
                except Exception as e:
                    logging.error('Меню бота - %s' % (e))

        elif command == u'данные с проходной(сегодняшнее число)':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной(сегодняшнее число)')],
                [dict(text='расписание')],
                [dict(text='главное меню')]
            ],resize_keyboard=True )
            # вывод команды
            try:
                await sqlquerydeffind(chat_id)
                await bot.sendMessage(chat_id, rezquery, reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))

        elif command == u'обновить':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='команда1')],
                [dict(text='главное меню')],],resize_keyboard=True )
            # вывод команды
            try:
                setting()
                await bot.sendMessage(chat_id, 'Настройки обновлены', reply_markup = markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))


        elif command == u'повторить запрос еще раз':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='инфо')],
                [dict(text='комманды')],
            ],resize_keyboard=True )
            try:
                await bot.sendMessage(chat_id, 'выберите раздел', reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))

        elif command == u'id':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='инфо')],
                [dict(text='комманды')],
            ],resize_keyboard=True )
            try:
                await bot.sendMessage(chat_id, 'Ваш ID: %s ' % (str(chat_id)), reply_markup=markup)
                
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))

#### МЕНЮ Куратора ##########################
    elif str(chat_id) in listtelegramidsholl:
        if content_type != 'text':
            return
        else:
            ok = 1
        command = msg['text'].lower()
        #print('ID ОТПРАВИТЕЛЯ: %s, СООБЩЕНИЕ: %s, ТИП КОНТЕНТА: %s, ТИП ЧАТА: %s;' % (str(chat_id), command, content_type, chat_type))

        if command == '/start':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной')],
                [dict(text='отсутствующие')],
                [dict(text='расписание звонков')],
            ],resize_keyboard=True )
            try:
                await bot.sendMessage(chat_id, 'чем воспользуетесь?', reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))

        elif command == u'расписание звонков':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной')],
                [dict(text='отсутствующие')],
                [dict(text='расписание звонков')],
            ],resize_keyboard=True )
            try:
                f = open('raspisanie.txt')
                w = f.read()
                await bot.sendMessage(chat_id, w, reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))
                try:
                    await bot.sendMessage(chat_id, 'Отсутствует', reply_markup=markup)
                except Exception as e:
                    logging.error('Меню бота - %s' % (e))

        elif command == u'данные с проходной':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной')],
                [dict(text='отсутствующие')],
                [dict(text='расписание звонков')],
            ],resize_keyboard=True )
            # вывод команды
            try:
                #print(chat_id)
                await sqlquerydeffind(chat_id)
                await bot.sendMessage(chat_id, rezquery, reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))

        elif command == u'отсутствующие':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной')],
                [dict(text='отсутствующие')],
                [dict(text='расписание звонков')],
            ],resize_keyboard=True )
            # вывод команды
            try:
                await sqlquerydefmissing(chat_id)
                await bot.sendMessage(chat_id, rezquery, reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))

        elif command == u'повторить запрос еще раз':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной')],
                [dict(text='отсутствующие')],
                [dict(text='расписание звонков')],
            ],resize_keyboard=True )
            try:
                await bot.sendMessage(chat_id, 'чем воспользуетесь?', reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))

        elif command == u'id':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной')],
                [dict(text='отсутствующие')],
                [dict(text='расписание звонков')],
            ],resize_keyboard=True )
            try:
                await bot.sendMessage(chat_id, 'Ваш ID: %s ' % (str(chat_id)), reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))

        ###ВРЕМЕННО
        elif command == u'обновить':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='команда1')],
                [dict(text='главное меню')],],resize_keyboard=True )
            # вывод команды
            try:
                setting()
                await bot.sendMessage(chat_id, 'Настройки обновлены', reply_markup = markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))
        

#### МЕНЮ Родитедей ########################
    elif str(chat_id) in listtelegramiduser:
        if content_type != 'text':
            print('WRITE RODITEL')
            return
        else:
            ok = 1
        command = msg['text'].lower()
        # print('ID ОТПРАВИТЕЛЯ: %s, СООБЩЕНИЕ: %s, ТИП КОНТЕНТА: %s, ТИП ЧАТА: %s;' % (str(chat_id), command, content_type, chat_type))

        if command == '/start':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной')],
                [dict(text='расписание звонков')]
            ],resize_keyboard=True )
            try:
                await bot.sendMessage(chat_id, 'чем воспользуетесь?', reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))

        elif command == u'расписание звонков':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной')],
                [dict(text='расписание звонков')]
            ],resize_keyboard=True )
            try:
                f = open('raspisanie.txt')
                w = f.read()
                await bot.sendMessage(chat_id, w, reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))
                try:
                    await bot.sendMessage(chat_id, 'Отсутствует', reply_markup=markup)
                except Exception as e:
                    logging.error('Меню бота - %s' % (e))

        elif command == u'данные с проходной':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной')],
                [dict(text='расписание звонков')]
            ])
            # вывод команды
            try:
                await sqlquerydeffind(chat_id)
                await bot.sendMessage(chat_id, rezquery, reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))

        elif command == u'повторить запрос еще раз':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной')],
                [dict(text='расписание звонков')]
            ],resize_keyboard=True )
            try:
                await bot.sendMessage(chat_id, 'чем воспользуетесь?', reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))
                
        elif command == u'id':
            markup = ReplyKeyboardMarkup(keyboard=[
                [dict(text='данные с проходной')],
                [dict(text='расписание звонков')],
            ],resize_keyboard=True )
            try:
                await bot.sendMessage(chat_id, 'Ваш ID: %s ' % (str(chat_id)), reply_markup=markup)
            except Exception as e:
                #print("ERROR: ", e)
                logging.error('Меню бота - %s' % (e))

    else:
        # если чат айди не соответствует разрешенному
        markup_protect = ReplyKeyboardMarkup(keyboard=[[dict(text='повторить запрос еще раз')]])
        try:
            await bot.sendMessage(chat_id, 'Вы не зарегистрированы. Обратитесь к АДМИНСТРАТОРУ В 241. Ваш ID для регистрации: %s ' % (str(chat_id)), reply_markup=markup_protect)
        except Exception as e:
            #print("ERROR: ", e)
            logging.error('Меню бота - %s' % (e))

        #print('НЕ ЗАРЕГИСТРИРОВАННЫЙ ID: %s, ДАТА: %s;' % (str(chat_id), datetime.today()))
        logging.info('НЕ ЗАРЕГИСТРИРОВАННЫЙ ID: %s, ДАТА: %s;' % (str(chat_id), datetime.today()))
        return


async def on_callback_query(msg):
    print('работает функция on_callback_query')


setting()

#TOKEN бота

TOKEN = "" #Токен телеграмм бота. ВСТАВТЕ СВОЙ

bot = telepot.aio.Bot(TOKEN)
loop = asyncio.get_event_loop()
# вызов списка функций для работы с api
loop.create_task(bot.message_loop({'chat': on_chat_message,
                                   'callback_query': on_callback_query}))

#запуск функции автоматической проверки в отдельном потоке
t = Thread(target=on_kidcontrol,)
t.start()

print('Работает. Программа запущена - ', datetime.strftime(datetime.now(),"%Y.%m.%d %H:%M:%S"))
logging.info('Работает. Программа запущена - %s '%(datetime.strftime(datetime.now(),"%Y.%m.%d %H:%M:%S")))
#Зацикливаем и тушим все
try:
    loop.run_forever()
finally:
    cur.close()
    con.close()
    loop.close()
