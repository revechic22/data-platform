import { test } from 'node:test';
import assert from 'node:assert/strict';
import { splitTitle, koQuery, makeIndex, lookup } from '../public/dict.js';

test('splitTitle reads the Korean name from KTO English titles', () => {
  assert.deepEqual(splitTitle('Gyeongbokgung Palace (경복궁)'), { en: 'Gyeongbokgung Palace', ko: '경복궁' });
  assert.deepEqual(splitTitle('Andong Gaemoksa Temple (개목사(안동))'), { en: 'Andong Gaemoksa Temple', ko: '개목사(안동)' });
  assert.deepEqual(splitTitle('추암조각공원 (Chuam Sculpture Park)'), { en: 'Chuam Sculpture Park', ko: '추암조각공원' });
  assert.deepEqual(splitTitle('10 Corso Como Cheongdam Branch [Tax Refund Shop](10꼬르소꼬모 청담점)').en, '10 Corso Como Cheongdam Branch');
  assert.equal(splitTitle('Jingwansa Temple (Seoul) [진관사(서울)]').ko, '진관사(서울)');
  assert.equal(splitTitle('YTN'), null);
});

test('koQuery drops notes Kakao cannot search', () => {
  assert.equal(koQuery('창덕궁과 후원 [유네스코 세계유산]'), '창덕궁과 후원');
  assert.equal(koQuery('조계사(서울)'), '조계사');
});

const index = makeIndex({ places: [
  ['Busan Haeundae Market', '부산 해운대시장', 129.16, 35.16, 79],
  ['Haeundae Beach', '해운대해수욕장', 129.16, 35.159, 76],
  ['Cheonjiyeonpokpo Falls', '천지연폭포', 126.55, 33.24, 76],
  ['Cheonjiyeon Leisure', '천지연레저', 126.56, 33.24, 75],
  ['LOTTE Mart Busan Branch', '롯데마트 부산점', 129.06, 35.16, 79],
  ['Gyeongbokgung Palace', '경복궁', 126.97, 37.57, 76],
] });
const kos = name => lookup(index, name).map(h => `${h.ko}:${h.how}`);

test('lookup: exact name first', () => assert.deepEqual(kos('Gyeongbokgung Palace'), ['경복궁:exact']));
test('lookup: ignores city prefixes but not a different kind of place', () =>
  assert.deepEqual(kos('Haeundae Market'), ['부산 해운대시장:words']));
test('lookup: word prefixes and kind synonyms (Waterfall = Falls)', () =>
  assert.equal(kos('Cheonjiyeon Waterfall')[0], '천지연폭포:words'));
test('lookup: a different city is not a match', () => assert.deepEqual(kos('Lotte Mart Seoul Station'), []));
