#!/usr/bin/env python3

import praw
import time
import youtube_dl
import glob
import os
import datetime
from simple_youtube_api.Channel import Channel
from simple_youtube_api.LocalVideo import LocalVideo
from PIL import Image, ImageDraw, ImageFont
import sqlite3
import random
import webbrowser

#set directory for videos to save and create db if it does not exist
directory = DIR_PATH
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
sql ='''CREATE TABLE IF NOT EXISTS BestOfReddit(WHATCOULDGOWRONG text, ABRUPTCHAOS text, FUNNYVIDEOS text, MINECRAFT text, PERFECTLYCUTSCREAMS text, MAYBEMAYBEMAYBE text, IDIOTSINCARS text)'''
cursor.execute(sql)
conn.commit()
conn.close()

#selects subreddit based on current day
def selectSub():
	currentDate = datetime.datetime.now()
	currentDay = currentDate.strftime("%A")
	if (currentDay == 'Monday'):
		return 'whatcouldgowrong'
	elif (currentDay == 'Tuesday'):
		return 'abruptchaos'
	elif (currentDay == 'Wednesday'):
		return 'funnyvideos'
	elif (currentDay == 'Thursday'):
		return 'minecraft'
	elif (currentDay == 'Friday'):
		return 'perfectlycutscreams'
	elif (currentDay == 'Saturday'):
		return 'maybemaybemaybe'
	else:
		return 'idiotsincars'

#gets top videos of the week from selected subreddit
def getVideos():
	reddit = praw.Reddit(BOT_NAME)
	subreddit = reddit.subreddit(selectSub())
	duration = 0
	posts = subreddit.top("week")
	output = {'outmpl': directory+'/.%(ext)s'}
	videos=[]

	for post in posts:
		try:
			#we don't want any NSFW content because it would violate youtube terms
			isNSFW = post.over_18
			#we don't want any gifs because we want to have audio
			isGIF = post.media['reddit_video'].get('is_gif')
			#we get the video length of each video we get so we can keep a running total
			videoLength = post.media['reddit_video'].get('duration')
			#set a random video duration of 10-15 minutes (in seconds) to upload
			randomDuration = random.randint(600, 900)
			if(not isNSFW and not isGIF and duration <= randomDuration):
				duration = duration + videoLength
				url = post.media['reddit_video'].get('fallback_url')
				url = url.split("?")[0]
				name = post.title[:30].rstrip() + ".mp4"
				#add to list to download
				videos.append((url,name))
		except:
			#sometimes videos have problems for whatever reason. it's not important we know why or what, as it is out of our control to fix
			pass

	#download all videos in our list
	for video in videos:
		with youtube_dl.YoutubeDL(output) as downloader:
			downloader.download([video[0],])

def convertVideos():
	#Add files to convert for FFMPEG
	convertList = open(PATH_TO_SAVE_TXT_TO,'w')
	videosDownloaded = glob.glob(directory + '*.mp4')
	index = 0
	for file in videosDownloaded:
		os.system('ffmpeg -i ' + file + ' -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1" convertedFile' + str(index) + '.mp4')
		os.system('ffmpeg -i convertedFile' + str(index) + '.mp4' + ' -c copy -bsf:v h264_mp4toannexb -f mpegts intermediate' + str(index) + '.ts')
		convertList.write('file ' + directory + 'intermediate' + str(index) + '.ts' + '\r\n')
		index = index + 1
	convertList.close()
	
def mergeVideos():
	#let ffmpeg take all the videos we downloaded and merge them into one file.
	os.system('ffmpeg -f concat -safe 0 -i PATH_TXT_FILE_IS -c copy output.mp4')
	uploadVideo()

def deleteVideos():
	#delete all *.mp4 and *.ts files as we no longer need them
	files = glob.glob(directory + '*.mp4')
	for file in files:
		os.remove(file)
	files = glob.glob(directory + '*.ts')
	for file in files:
		os.remove(file)	

def getVolume(currentDay):
	#this just gets our current video number in the series
	conn = sqlite3.connect(PATH_TO_DB)
	cursor = conn.cursor()
	volume = ''
	if(currentDay == 'Monday'):
		cursor.execute("SELECT WHATCOULDGOWRONG FROM BestOfReddit")
		volume =  cursor.fetchall()[0]
		conn.commit()
		conn.close()
	if(currentDay == 'Tuesday'):
		cursor.execute("SELECT ABRUPTCHAOS FROM BestOfReddit")
		volume =  cursor.fetchall()[0]
		conn.commit()
		conn.close()	
	if(currentDay == 'Wednesday'):
		cursor.execute("SELECT FUNNYVIDEOS FROM BestOfReddit")
		volume =  cursor.fetchall()[0]
		conn.commit()
		conn.close()
	if(currentDay == 'Thursday'):
		cursor.execute("SELECT MINECRAFT FROM BestOfReddit")
		volume =  cursor.fetchall()[0]
		conn.commit()
		conn.close()
	if(currentDay == 'Friday'):
		cursor.execute("SELECT PERFECTLYCUTSCREAMS FROM BestOfReddit")
		volume =  cursor.fetchall()[0]
		conn.commit()
		conn.close()
	if(currentDay == 'Saturday'):
		cursor.execute("SELECT MAYBEMAYBEMAYBE FROM BestOfReddit")
		volume =  cursor.fetchall()[0]
		conn.commit()
		conn.close()
	else:
		cursor.execute("SELECT IDIOTSINCARS FROM BestOfReddit")
		volume =  cursor.fetchall()[0]
		conn.commit()
		conn.close()

	return volume[0]

def createThumbnail(currentDay):
	#this handles creating the thumbnail for the videos based on the current day
	#uses a custom font on the system for the text and a predefined background image for each day
	if(currentDay == 'Monday'):
		image = Image.open('PATH_TO_IMG/whatcouldgowrong.png')
		draw = ImageDraw.Draw(image)
		text = "WHAT COULD\nGO WRONG?"
		text2 = "VOL. " + getVolume(currentDay)
		myFont = ImageFont.truetype('PATH_TO_FONT/Bangers-Regular.ttf', 500)
		draw.text((900,500), text, font=myFont, fill ='white', stroke_width=10, stroke_fill='black', align='center')
		draw.text((50,1600), text2, font=myFont, fill='red',stroke_width=10, stroke_fill='black', align='center')
		image.save("/home/pi/thumbnail.png") 
	elif(currentDay == 'Tuesday'):
		image = Image.open('PATH_TO_IMG/abruptchaos.png')
		draw = ImageDraw.Draw(image)
		text = "ABRUPT\nCHAOS"
		text2 = "VOL . " + getVolume(currentDay)
		myFont = ImageFont.truetype('PATH_TO_FONT/Bangers-Regular.ttf', 500)
		draw.text((1250,400), text, font=myFont, fill ='white', stroke_width=10, stroke_fill='black', align='center')
		draw.text((50,1600), text2, font=myFont, fill='red',stroke_width=10, stroke_fill='black', align='center')
		image.save("/home/pi/thumbnail.png") 
	elif(currentDay == 'Wednesday'):
		image = Image.open('PATH_TO_IMG/funnyvideos.png')
		draw = ImageDraw.Draw(image)
		text = "FUNNY\nVIDEOS"
		text2 = "VOL . " + getVolume(currentDay)
		myFont = ImageFont.truetype('PATH_TO_FONT/Bangers-Regular.ttf', 500)
		draw.text((1250,400), text, font=myFont, fill ='white', stroke_width=10, stroke_fill='black', align='center')
		draw.text((50,1600), text2, font=myFont, fill='red',stroke_width=10, stroke_fill='black', align='center')
		image.save("/home/pi/thumbnail.png") 
	elif(currentDay == 'Thursday'):
		image = Image.open('PATH_TO_IMG/minecraft.png')
		draw = ImageDraw.Draw(image)
		text = "MINECRAFT"
		text2 = "VOL . " + getVolume(currentDay)
		myFont = ImageFont.truetype('PATH_TO_FONT/Bangers-Regular.ttf', 500)
		draw.text((900,700), text, font=myFont, fill ='white', stroke_width=10, stroke_fill='black', align='center')
		draw.text((50,1600), text2, font=myFont, fill='red',stroke_width=10, stroke_fill='black', align='center')
		image.save("/home/pi/thumbnail.png") 
	elif(currentDay == 'Friday'):
		image = Image.open('PATH_TO_IMG/perfectlycutscreams.png')
		draw = ImageDraw.Draw(image)
		text = "PERFECTLY\nCUT\nSCREAMS"
		text2 = "VOL . " + getVolume(currentDay)
		myFont = ImageFont.truetype('PATH_TO_FONT/Bangers-Regular.ttf', 500)
		draw.text((1000,150), text, font=myFont, fill ='white', stroke_width=10, stroke_fill='black', align='center')
		draw.text((50,1600), text2, font=myFont, fill='red',stroke_width=10, stroke_fill='black', align='center')
		image.save("/home/pi/thumbnail.png") 
	elif(currentDay == 'Saturday'):
		image = Image.open('PATH_TO_IMG/maybemaybemaybe.png')
		draw = ImageDraw.Draw(image)
		text = "MAYBE\nMAYBE\nMAYBE"
		text2 = "VOL . " + getVolume(currentDay)
		myFont = ImageFont.truetype('PATH_TO_FONT/Bangers-Regular.ttf', 500)
		draw.text((1250,150), text, font=myFont, fill ='white', stroke_width=10, stroke_fill='black', align='center')
		draw.text((50,1600), text2, font=myFont, fill='red',stroke_width=10, stroke_fill='black', align='center')
		image.save("/home/pi/thumbnail.png") 
	else:
		image = Image.open('PATH_TO_IMG/idiotsincars.png')
		draw = ImageDraw.Draw(image)
		text = "IDIOTS\nIN CARS"
		text2 = "VOL . " + getVolume(currentDay)
		myFont = ImageFont.truetype('PATH_TO_FONT/Bangers-Regular.ttf', 500)
		draw.text((1250,400), text, font=myFont, fill ='white', stroke_width=10, stroke_fill='black', align='center')
		draw.text((50,1600), text2, font=myFont, fill='red',stroke_width=10, stroke_fill='black', align='center')
		image.save("/home/pi/thumbnail.png") 

def uploadVideo():
	#handles uploading to youtube
	#based on what day, we set title, description, tags, and increment the video number in the database
	#should probably but all these in the database too to clean up the code a bit
	print('Uploading video...')
	currentDate = datetime.datetime.now()
	currentDay = currentDate.strftime("%A")
	if (currentDay == 'Monday'):
		createThumbnail(currentDay)
		title = 'BEST OF REDDIT - WHAT COULD GO WRONG VOL.' + getVolume(currentDay)
		desc = 'Best of r/whatcouldgowrong'
		tags = ['reddit', 'whatcouldgowrong', 'fail', 'funny', 'meme', 'viral', 'compilation','best']
		conn = sqlite3.connect(PATH_TO_DB)
		cursor = conn.cursor()
		cursor.execute("SELECT WHATCOULDGOWRONG FROM BestOfReddit")
		prevVolume = cursor.fetchall()[0]
		currentVolume = int(prevVolume[0]) + 1
		cursor.execute("UPDATE BestOfReddit SET WHATCOULDGOWRONG = " + str(currentVolume))
		conn.commit()
		conn.close()

	elif (currentDay == 'Tuesday'):
		createThumbnail(currentDay)
		title = 'BEST OF REDDIT - ABRUPT CHAOS VOL.' + getVolume(currentDay)
		desc = 'Best of r/abruptchaos'
		tags = ['reddit', 'abrupt', 'fail', 'funny', 'meme', 'viral', 'awesome', 'chaos', 'compilation','best', 'disaster']
		conn = sqlite3.connect(PATH_TO_DB)
		cursor = conn.cursor()
		cursor.execute("SELECT ABRUPTCHAOS FROM BestOfReddit")
		prevVolume = cursor.fetchall()[0]
		currentVolume = int(prevVolume[0]) + 1
		cursor.execute("UPDATE BestOfReddit SET ABRUPTCHAOS = " + str(currentVolume))
		conn.commit()
		conn.close()

	elif (currentDay == 'Wednesday'):
		title = 'BEST OF REDDIT - FUNNY VIDEOS VOL.' + getVolume(currentDay)
		desc = 'Best of r/unexpected'
		tags = ['reddit', 'videos', 'fail', 'funny', 'meme', 'viral', 'compilation','best']
		conn = sqlite3.connect(PATH_TO_DB)
		cursor = conn.cursor()
		cursor.execute("SELECT FUNNYVIDEOS FROM BestOfReddit")
		prevVolume = cursor.fetchall()[0]
		currentVolume = int(prevVolume[0]) + 1
		cursor.execute("UPDATE BestOfReddit SET FUNNYVIDEOS = " + str(currentVolume))
		conn.commit()
		conn.close()

	elif (currentDay == 'Thursday'):
		createThumbnail(currentDay)
		title = 'BEST OF REDDIT -  MINECRAFT VOL.' + getVolume(currentDay)
		desc = 'Best of r/tiktokcringe'
		tags = ['reddit', 'minecraft', 'creative', 'fail', 'funny', 'meme', 'viral', 'gameplay', 'chill']
		conn = sqlite3.connect(PATH_TO_DB)
		cursor = conn.cursor()
		cursor.execute("SELECT MINECRAFT FROM BestOfReddit")
		prevVolume = cursor.fetchall()[0]
		currentVolume = int(prevVolume[0]) + 1
		cursor.execute("UPDATE BestOfReddit SET MINECRAFT = " + str(currentVolume))
		conn.commit()
		conn.close()

	elif (currentDay == 'Friday'):
		createThumbnail(currentDay)
		title = 'BEST OF REDDIT - PERFECTLY CUT SCREAMS VOL.' + getVolume(currentDay)
		desc = 'Best of r/perfectlycutscreams'
		tags = ['reddit', 'perfectlycutscreams', 'fail', 'funny', 'meme', 'viral' ,'scream', 'compilation','best']
		conn = sqlite3.connect(PATH_TO_DB)
		cursor = conn.cursor()
		cursor.execute("SELECT PERFECTLYCUTSCREAMS FROM BestOfReddit")
		prevVolume = cursor.fetchall()[0]
		currentVolume = int(prevVolume[0]) + 1
		cursor.execute("UPDATE BestOfReddit SET PERFECTLYCUTSCREAMS = " + str(currentVolume))
		conn.commit()
		conn.close()

	elif (currentDay == 'Saturday'):
		createThumbnail(currentDay)
		title = 'BEST OF REDDIT - MAYBE MAYBE MAYBE VOL.' + getVolume(currentDay)
		desc = 'Best of r/MaybeMaybeMaybe'
		tags = ['reddit', 'dank', 'fail', 'funny', 'meme', 'viral', 'compilation','best', 'maybe']
		conn = sqlite3.connect(PATH_TO_DB)
		cursor = conn.cursor()
		cursor.execute("SELECT MAYBEMAYBEMAYBE FROM BestOfReddit")
		prevVolume = cursor.fetchall()[0]
		currentVolume = int(prevVolume[0]) + 1
		cursor.execute("UPDATE BestOfReddit SET MAYBEMAYBEMAYBE = " + str(currentVolume))
		conn.commit()
		conn.close()

	else:
		createThumbnail(currentDay)
		title = 'BEST OF REDDIT - IDIOTS IN CARS VOL.' + getVolume(currentDay)
		desc = 'Best of r/idiotsincars'
		tags = ['reddit', 'idiots', 'fail', 'funny', 'meme', 'viral', 'car', 'truck', 'vehicle', 'compilation','best','accident','traffic']
		conn = sqlite3.connect(PATH_TO_DB)
		cursor = conn.cursor()
		cursor.execute("SELECT IDIOTSINCARS FROM BestOfReddit")
		prevVolume = cursor.fetchall()[0]
		currentVolume = int(prevVolume[0]) + 1
		cursor.execute("UPDATE BestOfReddit SET IDIOTSINCARS = " + str(currentVolume))
		conn.commit()
		conn.close()
	
	#this is handling the actual upload
	#google makes you jump through some hoops in order to automate
	#expect to have to confirm once a week at least to upload
	channel = Channel()
	channel.login(PATH_TO_CLIENT_SECRETS.JSON, PATH_T0_CREDENTIALS.STORAGE)
	video = LocalVideo(file_path=PATH_TO_VIDEO)
	video.set_title(title)
	video.set_description(desc)
	video.set_tags(tags)
	video.set_category("entertainment")
	video.set_default_language("en-US")
	video.set_embeddable(True)
	video.set_license("creativeCommon")
	video.set_privacy_status("public")
	video.set_public_stats_viewable(True)
	video.set_thumbnail_path(PATH_TO_THUMBNAIL)
	print('Connecting to Youtube...')
	video = channel.upload_video(video)

#calling various methods
getVideos()
convertVideos()
mergeVideos()
deleteVideos()
