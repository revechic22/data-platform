import { test } from 'node:test';
import assert from 'node:assert/strict';
import { parseCsv, parseInput, nameFromGoogleUrl, areaHints, rankCandidates } from '../public/match.js';

test('parseCsv handles quotes, commas and newlines', () => {
  const rows = parseCsv('Title,Note,URL\n"Cafe, Onion","line1\nline2",https://x\n');
  assert.deepEqual(rows, [['Title', 'Note', 'URL'], ['Cafe, Onion', 'line1\nline2', 'https://x']]);
});

test('nameFromGoogleUrl reads place and search URLs', () => {
  assert.equal(nameFromGoogleUrl('https://www.google.com/maps/place/London+Bagel+Museum/@37.57,126.98,17z'), 'London Bagel Museum');
  assert.equal(nameFromGoogleUrl('https://www.google.com/maps/search/Gwangjang%20Market/data=!4m2'), 'Gwangjang Market');
  assert.equal(nameFromGoogleUrl('https://maps.app.goo.gl/abc'), null);
  assert.equal(nameFromGoogleUrl('https://www.google.com/maps/search/37.5,126.9'), null);
});

test('parseInput reads a Takeout CSV and falls back to the URL name', () => {
  const csv = '﻿Title,Note,URL,Tags,Comment\nGyeongbokgung Palace,,https://www.google.com/maps/place/x,,\n,Hongdae,https://www.google.com/maps/place/Ugly+Bakery/@1,2,3z,,\n';
  assert.deepEqual(parseInput(csv), [
    { name: 'Gyeongbokgung Palace', note: '' },
    { name: 'Ugly Bakery', note: 'Hongdae' },
  ]);
});

test('parseInput reads pasted lines and drops duplicates', () => {
  assert.deepEqual(parseInput('Gwangjang Market\n\ngwangjang market\nhttps://www.google.com/maps/place/N+Seoul+Tower/@1,2'), [
    { name: 'Gwangjang Market', note: '' },
    { name: 'N Seoul Tower', note: '', url: 'https://www.google.com/maps/place/N+Seoul+Tower/@1,2' },
  ]);
});

test('areaHints maps English area words to Korean districts', () => {
  assert.deepEqual(areaHints('Starbucks Hongdae'), ['마포구']);
  assert.deepEqual(areaHints('somewhere'), []);
});

const doc = (id, place_name, address_name) => ({ id, place_name, address_name, road_address_name: '', category_name: 'a > b' });

test('rankCandidates prefers the branch in the hinted district', () => {
  const r = rankCandidates({ name: 'Starbucks Hongdae', note: '' }, [
    doc('1', '스타벅스 강남점', '서울 강남구 역삼동'),
    doc('2', '스타벅스 홍대점', '서울 마포구 서교동'),
  ]);
  assert.equal(r.best.id, '2');
  assert.equal(r.confidence, 'high');
  assert.ok(r.best.naverUrl.includes(encodeURIComponent('서울 마포구 스타벅스 홍대점')));
});

test('rankCandidates flags close calls for the user to check', () => {
  const r = rankCandidates({ name: 'Some Cafe', note: '' }, [doc('1', '카페A', '서울 중구'), doc('2', '카페B', '서울 중구')]);
  assert.equal(r.confidence, 'check');
  assert.equal(r.candidates.length, 2);
});

test('rankCandidates reports no match', () => {
  assert.equal(rankCandidates({ name: 'x' }, []).confidence, 'none');
});
