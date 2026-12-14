import Tabs from './Tabs'
import HeroArt from './HeroArt'
import LoginLinks from './LoginLinks'
import HomePopup from './HomePopup'
import { css, CONTACT_PHONE, SiteHeader, SiteFooter } from './site'

export const metadata = {
  title: '발명융합과학교실',
  description:
    '이론을 전달하는 주입식 수업이 아니라, 원리를 전달하고 스스로 실습하고 느끼며 실패를 통해 문제해결방법을 찾아보는 체험형 수업입니다.',
}

const COMPARE = {
  left: ['이론과 지식을 설명으로 듣는다', '정해진 답과 순서를 따라간다', '실패하면 틀린 것으로 끝난다'],
  right: ['문제를 스스로 발견하는 데서 시작한다', '만들어보고 고쳐보며 답을 찾아간다', '실패는 다음 아이디어의 재료가 된다'],
}

// 수업 진행 방식 뒤에 같은 틀로 붙는 큰 항목들
const BASES = [
  {
    id: 'how',
    eyebrow: '수업 운영의 바탕',
    title: '교육심리학을 바탕으로 수업을 운영합니다',
    lead: '약간의 도움으로 해낼 수 있는 수준에서 도전하게 하고(근접발달영역), 도움은 필요한 만큼만 주고 점점 줄입니다(비계). 대신 만들어주지 않고, 스스로 찾아 해결하도록 돕습니다.',
    leftTitle: '그냥 로봇수업',
    left: ['설명서대로 완성하면 끝난다', '막히면 선생님이 해결해준다', '시간 안에 끝내도록 재촉한다', '모두 같은 작품, 같은 진도로 나간다', '결과물을 칭찬한다'],
    right: ['불편한 점을 찾아 바꾸고 고쳐본다', '"몇 번까지 맞았어?" 질문과 단계별 힌트로 스스로 찾게 한다', '아이마다 다른 속도를 기다려준다', '대부분 해내고 한두 군데서 막히는 수준에 맞춰 진도를 조절한다', '과정과 바꿔본 방법을 칭찬한다'],
  },
  {
    eyebrow: '수업 구성의 원리',
    title: '근육이 자라는 순서에 맞춰 수업을 구성합니다',
    lead: '실제 근육은 몸에서 가까운 쪽부터 자랍니다. 어깨에서 손가락까지 먼저 힘이 생기고, 그다음에 정교함이 생깁니다. 교구의 조립 방식도 힘을 써서 잡기 → 정밀하게 잡기 → 돌리기와 양손 협응의 순서에 맞춰 구성합니다. 발달 속도는 아이마다 다릅니다.',
    leftTitle: '발달 순서를 고려하지 않은 구성',
    left: ['손 발달과 상관없이 교구를 고른다', '한 가지 조립 방식만 경험한다', '손에 버거운 동작부터 시작하기도 한다'],
    right: ['블럭형: 손가락으로 끼우고 누르며 먼저 성공을 경험한다', '리벳형: 정확한 구멍에 맞춰 꽂고 고정한다', '볼트너트형: 한 손으로 잡고 한 손으로 돌려 조인다'],
    grow: [
      ['어깨', '팔 전체를 크게 움직이는 힘'],
      ['팔꿈치', '팔을 굽히고 펴며 위치를 맞추는 힘'],
      ['손목', '손목을 받치고 돌리는 힘'],
      ['손가락', '집고 끼우는 힘, 그다음 정교한 움직임'],
    ],
  },
  {
    eyebrow: '동기와 성취의 원리',
    title: '작은 성공과 미션 달성으로 한 단계씩 올라갑니다',
    growLead: '교육심리학의 스몰윈(작은 성공)과 미션 달성의 심리를 적용합니다. 번호 하나를 해낼 때마다 성취를 느끼고, 미션을 달성하며 "나는 할 수 있다"는 자신감으로 다음 단계에 도전합니다. 단계는 학년이 아니라 아이의 실제 수준과 경험으로 나눕니다.',
    grow: [
      ['관찰·인지', '미션: 설명서를 보며 모양과 순서를 관찰하고, 틀린 곳을 스스로 찾아 작동시킵니다.'],
      ['응용', '미션: 배운 원리를 바꿔보고, 같은 기능을 다른 방법으로 만들어 비교합니다.'],
      ['설계·발명', '미션: 불편한 점을 문제로 정하고, 직접 설계해 만들고 설명합니다.'],
    ],
    training: '관찰하고, 순서를 따라가고, 스스로 문제를 찾아 해결하는 힘이 모든 공부의 바탕이 됩니다.',
  },
  {
    eyebrow: '수업의 약속',
    title: '아이가 마음 놓고 도전하는 교실을 만듭니다',
    growLead: '틀려도, 느려도 괜찮다고 믿어야 질문하고 다시 해볼 수 있습니다. 수업을 시작할 때 아이들과 이렇게 약속합니다.',
    grow: [
      ['속도는 모두 달라요', '자기 속도에 맞춰 만들고, 친구와 비교하지 않습니다.'],
      ['대신 만들어주지 않아요', '스스로 해냈을 때의 성취를 지킬 수 있게, 질문과 힌트로 돕습니다.'],
      ['친구는 선생님처럼 도와요', '내 것을 보여주고, 다른 점을 찾게 알려주고, 기다려줍니다.'],
    ],
  },
]

const FLOW = [
  ['다양한 경험하기', '과학, 항공, 우주, 로봇 등 다양한 활동을 직접 해봅니다. 경험이 쌓여야 문제도 보입니다.'],
  ['문제 발견하기', '해보는 과정에서 불편함과 생각대로 움직이지 않는 순간을 많이많이 겪어보고, 무엇이 다른지 말해봅니다. 불편함이 곧 발명의 출발점입니다.'],
  ['원인 찾고 해결하기', '"왜 안 될까?"를 묻고 어디까지 맞았는지 나눠 확인합니다. 브레인스토밍, 마인드맵, SCAMPER 같은 도구로 아이디어를 내고 직접 만들어봅니다.'],
  ['고치고 다시 확인하기', '고친 뒤 다시 실행해보고, 안 되면 처음 과정부터 반복합니다. 실패는 다음 아이디어의 재료입니다.'],
]

const SCAMPER = [
  ['S', '대체하기', 'Substitute', '재료나 부분을 다른 것으로 바꿔봅니다.', '플라스틱 빨대 → 종이 빨대'],
  ['C', '결합하기', 'Combine', '서로 다른 것을 하나로 합쳐봅니다.', '지우개가 달린 연필'],
  ['A', '응용하기', 'Adapt', '다른 분야의 아이디어를 가져와 써봅니다.', '도꼬마리 열매에서 떠올린 벨크로(찍찍이)'],
  ['M', '변형하기', 'Modify', '크기, 모양, 색을 바꾸거나 키우고 줄여봅니다.', '작게 접어 들고 다니는 접이식 우산'],
  ['P', '다른 용도로 쓰기', 'Put to another use', '원래 목적과 다르게 써봅니다.', '낡은 타이어로 만든 화분'],
  ['E', '제거하기', 'Eliminate', '없어도 되는 부분을 덜어내봅니다.', '날개 없는 선풍기'],
  ['R', '뒤집기 · 재배열', 'Reverse', '순서, 위치, 방향을 거꾸로 바꿔봅니다.', '거꾸로 세워두는 케첩 용기'],
]

const ADDSUB = {
  add: {
    title: '더하기',
    desc: '이미 있는 물건 두 개를 합쳐 새로운 쓸모를 만들어봅니다.',
    ex: ['지우개 + 연필', '알람 + 라디오', '우산 + 손전등'],
  },
  sub: {
    title: '빼기',
    desc: '핵심 기능만 남기고 나머지를 과감하게 덜어내봅니다. 정말 필요한 것이 무엇인지 보이기 시작합니다.',
    ex: ['우산에서 무엇을 뺄 수 있을까?', '버튼이 딱 하나뿐인 리모컨을 만든다면?', '이 물건의 가장 중요한 기능은 무엇일까?'],
  },
}

const METHODS = [
  ['브레인스토밍', '비판하지 않고, 떠오르는 아이디어를 되도록 많이 자유롭게 쏟아내는 방법입니다. 엉뚱한 생각이 좋은 아이디어의 출발점이 되기도 합니다.'],
  ['마인드맵', '중심 주제에서 가지를 뻗어가며 떠오른 생각을 그림처럼 정리하는 방법입니다. 생각의 연결과 빈틈이 눈에 보입니다.'],
  ['코딩적 사고', '아이디어를 컴퓨터가 이해하는 명령으로 옮겨 실제로 작동하게 만드는 방법입니다.'],
  ['디자인씽킹', '사용하는 사람의 마음에 공감해 문제를 정의하고, 아이디어를 내고, 간단히 만들어 시험해보며 고쳐가는 방법입니다.'],
  ['기초 발명 10대 원리', '여러 발명에서 반복해서 나타나는 기본적인 발상 원리를 정리한 것으로, 발명을 시작하는 첫 도구가 됩니다.'],
  ['트리즈(TRIZ)의 40가지 발명원리', '수많은 특허를 분석해 정리한 창의적 문제해결 이론(러시아 알트슐러)의 핵심 도구로, 문제를 푸는 40가지 발명 원리를 배웁니다.'],
]

const ROOM_STEPS = [
  ['로그인', '선생님이 알려준 아이디와 비밀번호로 들어갑니다.'],
  ['프로젝트 만들기', '이름을 붙여 새 프로젝트를 시작하거나, 저장해 둔 작업을 이어서 합니다.'],
  ['설계하기', '타공판, 기둥, 경첩, +연결대, 종이테이프, 직선레일을 3D 공간에 놓고 공을 굴려 목표 깃발까지 보내봅니다.'],
  ['저장하고 제출', '나갈 때 작업이 저장되고, 완성하면 과제를 제출합니다.'],
]



const FAQ = [
  ['1회 수업은 몇 분인가요?', '초등학교 방과후의 경우 일주일에 한 번, 80분~100분 수업이 기본입니다.'],
  ['특강은 보통 몇 시간, 몇 회인가요?', '수업 형태에 따라 다릅니다.'],
  ['한 반은 몇 명까지인가요?', '인원 제한은 없으며, 진행 장소나 상황에 따라 결정됩니다.'],
  ['학생이 따로 준비할 것이 있나요? 교구와 재료는 누가 제공하나요?', '준비할 것은 없습니다. 특이사항이 없는 경우 교구와 재료는 모두 선생님이 준비합니다.'],
  ['코딩이나 과학 지식이 없어도 들을 수 있나요?', '네, 수업 특성상 사전 지식이 없어도 수업이 가능합니다.'],
  ['분기나 학기마다 어떤 과목을 어떤 순서로 배우나요?', '항공과학, 우주과학, 과학실험, 로봇과학, 발명과학, 생활과학을 분기나 학기 진행 상황에 따라 골고루 진행합니다.'],
  ['만든 작품은 가져갈 수 있나요?', '당일 수업에 따라 가져갈 결과물이 있기도 합니다. 다만 골드버그 장치는 부피가 커서 결과물을 분해하기 때문에 가져갈 수 없습니다.'],
  ['발표나 전시가 있나요?', '학교 일정에 따라 진행하기도 합니다.'],
  ['수업은 어떻게 신청하나요?', '방과후의 경우 학교에서 신청 안내가 나갑니다.'],
  ['학교, 문화센터, 기업에서 수업을 요청하려면 어떻게 하나요?', 'PHONE'],
  ['집에서도 온라인 설계실을 쓸 수 있나요?', '수업에 참여하는 학생은 집에서도 설계가 가능합니다.'],
  ['아이가 막히면 선생님이 만들어주나요?', '대신 만들어주지 않습니다. 어디까지 맞았는지 묻고 단계별 힌트를 주어 스스로 찾도록 돕습니다.'],
  ['저학년이나 처음 하는 아이도 따라갈 수 있나요?', '단계를 학년이 아니라 아이의 실제 수준과 경험에 맞춰 나누고, 아이마다 자기 속도로 진행합니다.'],
  ['결석하면 보강이 되나요?', '학교 규정에 따릅니다.'],
  ['수강료는 얼마인가요?', '수업을 진행하는 단체와 협의합니다.'],
]

const OPS_TABS = [
  {
    id: 'type',
    label: '수업 형태',
    content: (
      <div className="bigchips">
        <span className="bigchip">특강형</span>
        <span className="bigchip">방과후형</span>
      </div>
    ),
  },
  {
    id: 'after',
    label: '방과후 운영',
    content: (
      <div className="stats">
        {[
          ['분기제', '12회 × 4분기'],
          ['학기제', '24회 × 2학기'],
          ['방학', '방학특강'],
        ].map(([label, value]) => (
          <div className="stat" key={label}>
            <div className="stat-label">{label}</div>
            <div className="stat-value">{value}</div>
          </div>
        ))}
      </div>
    ),
  },
  {
    id: 'place',
    label: '진행 장소',
    content: (
      <div className="bigchips">
        <span className="bigchip">방과후</span>
        <span className="bigchip">문화센터</span>
      </div>
    ),
  },
  {
    id: 'level',
    label: '수업 대상',
    content: (
      <div className="bigchips">
        {['초등', '중등', '고등', '대학', '기업'].map((c) => (
          <span className="bigchip" key={c}>{c}</span>
        ))}
      </div>
    ),
  },
]

// 과목별 활동은 웹에서 조사한 일반적인 방과후 수업 내용을 바탕으로 정리한 것이다(실제 수업과 다르면 수정).
const SUBJECTS = [
  {
    id: 'air',
    label: '항공과학',
    desc: '하늘을 나는 원리를 발명의 눈으로 만나고, 직접 만들어 날려보는 수업',
    topics: [
      '종이비행기를 접어 날리며 날개 모양과 각도에 따라 달라지는 비행 관찰하기',
      '글라이더와 고무동력기를 만들어 멀리, 오래 날려보기',
      '뜨는 힘(양력)과 앞으로 나아가는 힘(추력) 알아보기',
      '드론을 조립해보고 기본 비행 원리 체험하기',
    ],
  },
  {
    id: 'space',
    label: '우주과학',
    desc: '태양계에서 우주 탐사까지, 우주를 발명의 눈으로 만나는 수업',
    topics: [
      '공기의 힘으로 날아가는 로켓을 만들어 발사해보기',
      '태양계 행성의 크기와 거리를 몸으로 비교해보기',
      '별자리와 북극성을 찾아보기',
      '우주 탐사기지를 설계하고 누리호 모형 만들어보기',
    ],
  },
  {
    id: 'exp',
    label: '과학실험',
    desc: '직접 보고 만지고 실험하며 원리를 알아가는 수업',
    topics: [
      '풍선 로켓, 낙하산, 고무줄 자동차처럼 원리가 담긴 작품 만들어보기',
      '병 속 회오리, 용암 램프처럼 눈으로 확인하는 실험 해보기',
      '공기, 물질의 상태 변화, 전기와 자석, 지구와 우주 등 교과와 이어지는 주제 탐구하기',
    ],
  },
  {
    id: 'robot',
    label: '로봇과학',
    desc: '로봇이 움직이는 원리를 배우고 내가 생각한 로봇을 만드는 수업',
    topics: [
      '부품을 조립해 단계별로 다양한 로봇 만들어보기',
      '로봇의 구조와 동작 원리 익히기',
      '미션, 경주, 배틀로 만든 로봇 시험해보기',
      '공구 사용법과 기초 코딩을 익히고 창작 로봇 만들어보기',
    ],
  },
  {
    id: 'invent',
    label: '발명과학',
    desc: '발명의 눈으로 문제를 찾고 직접 만들어보는 수업',
    topics: [
      'SCAMPER와 더하기·빼기 기법으로 익숙한 물건 비틀어보기',
      '브레인스토밍과 마인드맵으로 아이디어 넓히기',
      '트리즈의 발명원리로 문제 해결 방법 배우기',
    ],
    feature: {
      title: '대표 활동 · 골드버그 장치 만들기',
      lines: [
        '골드버그 장치는 아주 간단한 일을 일부러 여러 단계의 연쇄 작동으로 해내는 장치입니다.',
        '3D 설계 도구로 먼저 설계해보고, 그대로 실물로 만들어봅니다. 만들다 보면 생각대로 되지 않는 순간이 오고, 그때 고쳐보는 경험이 수업의 핵심입니다.',
      ],
      bullets: ['3D 공간에서 부품을 놓고 공을 굴려보기', '타공판 · 기둥 · 경첩 · +연결대 · 직선레일', '설계한 그대로 실물로 만들어보기'],
    },
  },
  {
    id: 'life',
    label: '생활과학',
    desc: '우리 주변 생활 속 현상에 숨은 과학 원리를 찾아보는 수업',
    topics: [
      '우유에 색소와 세제를 떨어뜨려 표면장력이 달라지는 모습 관찰하기',
      '접은 종이꽃이 물에서 펼쳐지는 모세관 현상 실험하기',
      '물질의 성질, 전기와 자석, 빛 같은 교과 개념을 생활 속 사례로 만나기',
    ],
  },
]

const SUBJECT_TABS = SUBJECTS.map((sub) => ({
  id: sub.id,
  label: sub.label,
  content: (
    <div className="subject-panel">
      <h3>{sub.label}</h3>
      <p className="subject-desc">{sub.desc}</p>
      {sub.topics && (
        <ul className="topic-list">
          {sub.topics.map((t) => (
            <li key={t}>{t}</li>
          ))}
        </ul>
      )}
      {sub.feature && (
        <div className="subject-feature">
          <h4>{sub.feature.title}</h4>
          {sub.feature.lines.map((l) => (
            <p key={l}>{l}</p>
          ))}
          <ul>
            {sub.feature.bullets.map((b) => (
              <li key={b}>{b}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  ),
}))

function renderBase(b) {
  return (
          <section key={b.title} id={b.id}>
            <p className="eyebrow">{b.eyebrow}</p>
            <h2>{b.title}</h2>
            {b.lead && <p className="section-lead">{b.lead}</p>}
            {b.left && (
              <div className="compare">
                <div className="col">
                  <h3>{b.leftTitle}</h3>
                  <ul>{b.left.map((t) => <li key={t}>{t}</li>)}</ul>
                </div>
                <div className="col hl">
                  <h3>발명융합과학교실</h3>
                  <ul>{b.right.map((t) => <li key={t}>{t}</li>)}</ul>
                </div>
              </div>
            )}
            {b.grow && (
              <>
                <p className="section-lead" style={b.left ? { marginTop: 40 } : undefined}>{b.growLead}</p>
                <div className={b.grow.length === 3 ? 'steps three' : 'steps'}>
                  {b.grow.map(([title, desc]) => (
                    <div className="step" key={title}>
                      <h3>{title}</h3>
                      <p>{desc}</p>
                    </div>
                  ))}
                </div>
              </>
            )}
            {b.training && (
              <p className="summary" style={{ marginTop: 40 }}>
                이 과정은 <em>공부를 하기 위한 기본 훈련</em>을 하는 과정입니다. {b.training}
              </p>
            )}
          </section>
  )
}

// 첫 화면 롤링에 가운데와 마지막, 두 번 나온다
const TEACHER_SLIDE = <span><em>아무나 지도하지 않습니다.</em> 연수를 통해 <em>융합적</em>이고, <em>아이들의 심리</em>를 알고, 해당 분야에 <em>전문적인 선생님</em>이 지도하는 수업입니다</span>

export default function Home() {
  return (
    <>
      <style dangerouslySetInnerHTML={{ __html: css }} />
      <SiteHeader />
      <HomePopup />
      <div className="wrap">

        <div className="hero">
          <div className="hero-inner">
            <span className="kicker">발명융합과학교실 수업 소개</span>
            <h1 className="roll">
              <span>이론을 전달하는 <em>주입식 수업</em>이 아니라, 원리를 전달하고 <em>스스로 실습하고 느끼며</em> 실패를 통해 문제해결방법을 찾아보는 <em>체험형 수업</em>입니다</span>
              <span><em>교육심리학</em>을 바탕으로, 대신 만들어주지 않고 <em>스스로 해결</em>하도록 돕는 수업입니다</span>
              {TEACHER_SLIDE}
              <span><em>근육이 자라는 순서</em>에 맞춰, 쉬운 조립에서 <em>정교한 조립</em>으로 나아가는 수업입니다</span>
              <span><em>작은 성공</em>과 <em>미션 달성</em>을 거치며, <em>공부를 하기 위한 기본 훈련</em>을 하는 수업입니다</span>
              {TEACHER_SLIDE}
            </h1>
            <div className="roll-dots" aria-hidden="true"><i /><i /><i /><i /><i /><i /></div>
            <p className="lead">
              발명 수업의 성패는 거창한 재료보다, 문제를 발견하는 관점과 실패를 두려워하지 않고 만들어보는 과정을 설계하는 데 달려 있습니다.
            </p>
            <div className="hero-cta">
              <LoginLinks variant="hero" />
              <a className="btn big" href="#how">수업 방식 보기</a>
            </div>
          </div>
          <HeroArt />
        </div>

        <p className="summary">
          결국 발명융합과학교실은 <em>다양한 경험</em>을 하면서 <em>불편함</em>을 많이많이 겪어보고, 그 <em>문제를 스스로 해결</em>해보는 수업입니다.
        </p>

        {renderBase(BASES[0])}

        <section>
          <p className="eyebrow">다른 수업과 무엇이 다른가요</p>
          <h2>비슷해 보이지만, 수업을 진행하는 방식이 다릅니다</h2>
          <p className="section-lead">
            발명융합과학교실은 다양한 과학 수업과 비슷해 보이지만, 지식을 전달하는 데서 끝나지 않습니다.
          </p>
          <div className="compare">
            <div className="col">
              <h3>지식 전달 중심 수업</h3>
              <ul>{COMPARE.left.map((t) => <li key={t}>{t}</li>)}</ul>
            </div>
            <div className="col hl">
              <h3>발명융합과학교실</h3>
              <ul>{COMPARE.right.map((t) => <li key={t}>{t}</li>)}</ul>
            </div>
          </div>
        </section>

        <section>
          <p className="eyebrow">수업의 흐름</p>
          <h2>경험하고, 불편함을 만나고, 해결해봅니다</h2>
          <p className="section-lead">문제를 해결하는 방식을 배워보는 것이 수업의 중심입니다. 코딩의 디버깅처럼 문제를 찾고, 원인을 좁혀, 고치고 다시 확인합니다.</p>
          <div className="steps">
            {FLOW.map(([title, desc]) => (
              <div className="step" key={title}>
                <h3>{title}</h3>
                <p>{desc}</p>
              </div>
            ))}
          </div>
        </section>

        {BASES.slice(1).map(renderBase)}

        <section>
          <p className="eyebrow">발상법</p>
          <h2>기존 사물을 비틀어서 새로운 것을 떠올립니다</h2>
          <p className="section-lead">
            <b>SCAMPER(스캠퍼) 기법</b>은 기존 사물을 비틀어보는 대표적인 발상법입니다. 일곱 가지 질문을 던지며 익숙한 물건을 새롭게 바라봅니다.
          </p>
          <div className="scamper">
            {SCAMPER.map(([letter, ko, en, desc, ex]) => (
              <div className="sc" key={letter}>
                <b>{letter}</b>
                <div>
                  <h3>{ko}</h3>
                  <small>{en}</small>
                  <p>{desc}</p>
                  <span className="ex">예) {ex}</span>
                </div>
              </div>
            ))}
          </div>
          <div className="addsub">
            {[ADDSUB.add, ADDSUB.sub].map((a) => (
              <div className="card" key={a.title}>
                <p className="eyebrow">기초 발상 연습</p>
                <h3>{a.title} 기법</h3>
                <p>{a.desc}</p>
                <ul>{a.ex.map((e) => <li key={e}>{e}</li>)}</ul>
              </div>
            ))}
          </div>
        </section>

        <section>
          <p className="eyebrow">문제 해결 방법</p>
          <h2>아이디어를 넓히는 도구를 배웁니다</h2>
          <p className="section-lead">아이디어를 넓히고, 정리하고, 실제로 움직이게 만드는 여섯 가지 도구를 배웁니다.</p>
          <div className="methods">
            {METHODS.map(([title, desc]) => (
              <div className="method" key={title}>
                <h3>{title}</h3>
                <p>{desc}</p>
              </div>
            ))}
          </div>
        </section>

        <section id="subjects">
          <p className="eyebrow">수업 과목</p>
          <h2>다양한 과목으로 구성되어 있습니다</h2>
          <p className="section-lead">탭을 눌러 과목별 수업을 확인해보세요.</p>
          <Tabs items={SUBJECT_TABS} label="수업 과목" panelClass="block" />
        </section>

        <section id="ops">
          <p className="eyebrow">수업 운영</p>
          <h2>특강형도 방과후형도 모두 가능합니다</h2>
          <p className="section-lead">기관과 대상에 맞춰 수업을 운영할 수 있습니다. 아래 탭을 눌러 확인해보세요.</p>
          <Tabs items={OPS_TABS} label="수업 운영 안내" />
        </section>

        <section>
          <p className="eyebrow">발명융합과학교실 온라인 설계실</p>
          <h2>내 계정으로 들어가서 설계하고, 이어서 만듭니다</h2>
          <p className="section-lead">학교에서도 집에서도, 선생님이 만들어준 내 계정으로 들어가 3D 설계를 이어갈 수 있습니다.</p>
          <div className="steps">
            {ROOM_STEPS.map(([title, desc]) => (
              <div className="step" key={title}>
                <h3>{title}</h3>
                <p>{desc}</p>
              </div>
            ))}
          </div>
        </section>

        <section id="faq">
          <p className="eyebrow">자주 묻는 질문</p>
          <h2>궁금하신 점을 모았습니다</h2>
          <div className="faq">
            {FAQ.map(([q, a]) => (
              <details key={q}>
                <summary>{q}</summary>
                <p className="ans">
                  {a === 'PHONE' ? (
                    <>
                      <a href={'tel:' + CONTACT_PHONE.replace(/-/g, '')}>{CONTACT_PHONE}</a>로 문의해 주세요.
                    </>
                  ) : (
                    a
                  )}
                </p>
              </details>
            ))}
          </div>
        </section>

        <div className="cta">
          <h2>발명융합과학교실에 들어가기</h2>
          <p>선생님이 알려준 아이디와 비밀번호로 로그인하세요.</p>
          <div className="cta-actions">
            <LoginLinks variant="cta" />
          </div>
        </div>
        <SiteFooter />
      </div>
    </>
  )
}
