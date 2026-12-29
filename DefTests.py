#!/usr/bin/python2
# -*- coding: utf_8 -*-

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import quodlibet_filesorter



#####TESTS########

TM = quodlibet_filesorter

class Pathnormalizer_test (unittest.TestCase):
	""" Corrects erroneous paths.
		"""
	known_values = (
		('//home///pablo/Musica//folder/song.mp3','/home/pablo/Musica/folder/song.mp3'),
		)
	def test_CharChange (self):
		for example, validate in self.known_values:
			result = TM.Pathnormalizer (example)
			self.assertEqual (result, validate)


class CharChange_test (unittest.TestCase):
	"""Replaces character in a string with assigned values
		"""
	known_values = (
		('a string to\nreplace','a string to replace'),
		('a string\tto replace','a string to replace'),
		('a string\nto\treplace~again','a string to replace-again'),
		('a string to\nreplace','a string to replace'),
		('the same/again and\tagain','the sameagain and again')
		)
	def test_CharChange (self):
		for example, validate in self.known_values:
			result = TM.CharChange (example)
			self.assertEqual (result, validate)

class Getchunklist_test (unittest.TestCase):
	'''testing Getchunklist function'''
	known_values = (
		(
			('~/Genre/<artist>/<album>/[<cd> -][<track> -]<title>.<ext>', '[]'),
			[	'~/Genre/<artist>/<album>/',
				'[<cd> -]',
				'[<track> -]',
				'<title>.<ext>']
			),
		(
			('~/albumes/<autor>/<album>/[<cd> - ][<track> - ]<title>.<ext>', '[]'),
			[	'~/albumes/<autor>/<album>/',
				'[<cd> - ]',
				'[<track> - ]',
				'<title>.<ext>']
			),
		(
			('/albumes/<autor>/<album>', '[]'),
			[	'/albumes/<autor>/<album>',
				]
			),

		(
			('[optional1][optional2][optional3]', '[]'),
			[	'[optional1]',
				'[optional2]',
				'[optional3]',]
			),
		(		
			('chunk0[optional1][optional2][optional3]', '[]'),
			[	'chunk0',
				'[optional1]',
				'[optional2]',
				'[optional3]',]
			),
		(		
			('chunk0[optional1][optional2][optional3]LastChunk', '[]'),
			[	'chunk0',
				'[optional1]',
				'[optional2]',
				'[optional3]',
				'LastChunk',]
			),
		(		
			('chunk0[optional1][optional2]middle[optional3]LastChunk', '[]'),
			[	'chunk0',
				'[optional1]',
				'[optional2]',
				'middle',
				'[optional3]',
				'LastChunk',]
			),


		)

	def test_Getchunklist (self):
		''' an empty string returns another empty string'''
		for example, validate in self.known_values:
			result = TM.Getchunklist (example[0],example[1])
			self.assertEqual (result, validate)

class Nextfilenumber_test (unittest.TestCase):
	""" test for Nextfilenumber function """
	known_values = (
		("file.jpg", "file(0).jpg"),
		("file1.jpg", "file1(0).jpg"),
		("file(0).jpg", "file(1).jpg"),
		("file(222).jpg", "file(223).jpg"),
		("file33", "file33(0)"),
		("file(33)", "file(34)"),
		("file(-1)", "file(-1)(0)"),
		("file.","file(0)."),
		("file(10).", "file(11)."),
		("file(X).jpg", "file(X)(0).jpg"),
		)
	def test_known_input (self):
		for inputfile, outputfile in self.known_values:
			result = TM.Nextfilenumber (inputfile)
			self.assertEqual (outputfile, result)
	def test_mad_values (self):
		self.assertRaises (TM.EmptyStringError, TM.Nextfilenumber, "")
		pass


class Filemove_test (unittest.TestCase):
	def setUp (self):
		folder = tempfile.TemporaryDirectory()
		self.addCleanup(folder.cleanup)
		self.root = folder.name

	def test_same_file_on_rescan (self):
		origin = os.path.join(self.root, "Cover.jpg")
		Path(origin).touch()
		for dest in (origin, os.path.join(self.root, ".", "Cover.jpg")):
			with self.subTest(dest=dest):
				self.assertEqual(TM.Filemove(origin, dest), origin)
				self.assertEqual(os.listdir(self.root), ["Cover.jpg"])

	def test_case_insensitive_destination (self):
		origin = os.path.join(self.root, "Cover.jpg")
		dest = os.path.join(self.root, "cover.jpg")
		Path(origin).touch()
		if not os.path.exists(dest):
			self.skipTest("Case-sensitive filesystem")
		with patch.object(TM, "dummy", True):
			self.assertEqual(TM.Filemove(origin, dest), origin)
		self.assertEqual(TM.Filemove(origin, dest), origin)
		self.assertEqual(os.listdir(self.root), ["Cover.jpg"])

	def test_real_collision_then_rescan (self):
		origin = os.path.join(self.root, "incoming.jpg")
		dest = os.path.join(self.root, "cover.jpg")
		numbered = os.path.join(self.root, "cover(0).jpg")
		Path(origin).write_bytes(b"incoming")
		Path(dest).write_bytes(b"existing")
		self.assertEqual(TM.Filemove(origin, dest), numbered)
		alias = os.path.join(self.root, ".", "cover.jpg")
		self.assertEqual(TM.Filemove(numbered, alias), numbered)
		self.assertEqual(Path(dest).read_bytes(), b"existing")
		self.assertEqual(Path(numbered).read_bytes(), b"incoming")

	def test_same_directory (self):
		origin = os.path.join(self.root, "artwork")
		os.mkdir(origin)
		dest = os.path.join(self.root, ".", "artwork")
		self.assertEqual(TM.Filemove(origin, dest), origin)
		self.assertEqual(os.listdir(self.root), ["artwork"])


if __name__ == '__main__':
	unittest.main()

