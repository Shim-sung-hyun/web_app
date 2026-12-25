/* 차름 홈 베타 — 처음 들어 있는 게시판과 글.
   제목은 지금 홈(www.charum.org)에 공개된 것. 본문은 옮기기 전이라 지금 홈으로 잇는다. count는 2026-12-25 공개 글 수(sitemap.xml). */
window.CHARUM_SEED = {
  boards: [
    { id: 'StoryWith', group: '이야기', name: '함께라면 즐거운 이야기', type: 'list', count: 275 },
    { id: 'storyculture', group: '이야기', name: '인간을 인간답게 하는 문화 이야기', type: 'list', count: 99 },
    { id: 'storyBong', group: '이야기', name: '봉단이 함께한 날들', type: 'list', count: 26 },
    { id: 'newedu', group: '교육', name: '가르친다는 것에 대하여', type: 'list', count: 82 },
    { id: 'golesson', group: '교육', name: '나누고 싶은 수업', type: 'gallery', count: 266 },
    { id: 'classnotice', group: '교육', name: '학급 운영의 여러 모습', type: 'list', count: 297 },
    { id: 'webapp', group: '자료실', name: '학습용 웹앱', type: 'gallery', count: 13 },
    { id: 'store', group: '자료실', name: '자료 창고', type: 'list', count: 307 },
    { id: 'whitus', group: '소식', name: '알림 받기/알리기', type: 'list', count: 493 }
  ],
  books: [
    { id: 'k1', title: '감정적 인간', sub: '그냥 피고 그냥 지는 당신의 모든 감정에 대하여', links: [] },
    { id: 'k2', title: '우린 좀 특별한 통신을 했답니다', links: [] }
  ],
  /* 웹앱 글: 본문은 저장소의 설명서를 그대로 불러온다 */
  apps: [
    ['a001', '001/shape-finder', '도형 찾기'],
    ['59282', '002/picture-puzzle', '내 그림 퍼즐'],
    ['59262', '003/rainbow-finder', '무지개 찾기'],
    ['59241', '004/poem-recite', '시 외우기'],
    ['59205', '005/place-value', '큰 수 읽기'],
    ['59200', '006/place-count', '자리 이름 익히기'],
    ['59806', '007/word-learn', '낱말 익히기'],
    ['59860', '008/animal-home', '동물원 1편 · 동물이 사는 곳'],
    ['59934', '009/animal-riddle', '동물원 2편 · 동물 다섯 고개'],
    ['60012', '010/material-sort', '무엇으로 만들었을까'],
    ['a011', '011/color-score', '색깔 악보'],
    ['59987', '012/popart', '팝아트 변환기']
  ],
  posts: [
    ['StoryWith', '51988', '신정정치'],
    ['StoryWith', '2079', '눈치빠른 녀석들....'],
    ['storyculture', '50458', '앎의 나무-인간 인지능력의 생물학적 뿌리'],
    ['storyBong', '54290', '강아지 신부전증 증상'],
    ['newedu', '50920', '자폐스펙트럼 장애에 대하여 1_정신질환 진단 및 통계 편람'],
    ['golesson', '55484', '분리수거의 달인'],
    ['golesson', '45977', '기체의 무게'],
    ['golesson', '43814', '젖은 수채화 그리기로 동화책 만들기'],
    ['golesson', '24789', '사이다 만들기'],
    ['golesson', '24157', '빛의 굴절 - 물과 식용유 렌즈'],
    ['golesson', '23744', '달의 모양과 위치 변화 관찰'],
    ['classnotice', '54113', '14주 소식_다람쥐 쳇바퀴'],
    ['store', '56751', '2022 개정 특수학교 교육과정 총론 해설서'],
    ['store', '56222', '언어의 이해_피진어와 크레올어'],
    ['store', '848', '우분투에 대하여'],
    ['whitus', '18250', '크림치즈 만들기']
  ]
};
