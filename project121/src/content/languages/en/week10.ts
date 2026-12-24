import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 10 — Listening: active listening, paraphrasing, clarification, misunderstandings, needs discussions. */
export const EN_WEEK_10: Lesson[] = [
  {
    ...META,
    id: 'en-w10-l1',
    week: 10,
    order: 46,
    level: 'upper-intermediate',
    topic: 'Listening and clarifying',
    title: 'Active listening signals',
    objective: 'Show you are listening with short, natural responses.',
    minutes: 12,
    prerequisites: ['en-w09-l5'],
    explanation:
      "Good communication is half listening. Short signals like 'I see' or 'That makes sense' tell the speaker you are following, without interrupting. Reacting to feelings ('That must have been stressful') builds connection. These short phrases also give you a calm, easy way to take part in a conversation without needing a long answer.",
    vocab: [
      {
        id: 'en-w10-l1-p1',
        target: 'I see.',
        meaning: 'Shows you understand and are following.',
        example: { target: 'I see. So the viewing was moved to Friday.', meaning: 'Listening signal.' },
      },
      {
        id: 'en-w10-l1-p2',
        target: 'That makes sense.',
        meaning: "Shows you understand the other person's reasoning.",
        example: { target: 'That makes sense. Families would want a school nearby.', meaning: 'Agreement with logic.' },
      },
      {
        id: 'en-w10-l1-p3',
        target: 'Go on.',
        meaning: 'Encourages someone to continue.',
        example: { target: 'Interesting — go on.', meaning: 'Encouraging.' },
        register: 'informal',
      },
      {
        id: 'en-w10-l1-p4',
        target: 'That must have been …',
        meaning: "Responds to someone's feelings about an experience.",
        example: { target: 'You moved house during the launch? That must have been exhausting.', meaning: 'Empathy.' },
      },
      {
        id: 'en-w10-l1-p5',
        target: 'Really? How come?',
        meaning: 'Shows surprise and asks for the reason.',
        example: { target: 'Really? How come the client changed their mind?', meaning: 'Curious follow-up.' },
        register: 'informal',
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w10-l1-q1',
        prompt: 'A colleague says, "I had to redo the whole presentation last night." Which response shows empathy?',
        options: ['Okay.', 'That must have been frustrating.', 'I also had a presentation once.'],
        answerIndex: 1,
      },
      {
        kind: 'match',
        id: 'en-w10-l1-q2',
        prompt: 'Match each signal to its use.',
        pairs: [
          { left: 'I see.', right: 'I am following' },
          { left: 'That makes sense.', right: 'I understand your reasoning' },
          { left: 'Go on.', right: 'Please continue' },
          { left: 'That must have been …', right: 'I understand your feelings' },
        ],
      },
      {
        kind: 'typed',
        id: 'en-w10-l1-q3',
        prompt: 'Complete: "Really? How ___?" (asking why, informally)',
        answers: ['come'],
      },
    ],
    speaking: {
      prompt: 'Listen to a short podcast clip, video or a friend talking for a minute. Afterwards, practise aloud: say three listening signals you could have used, then summarise what you heard in 30–45 seconds.',
      seconds: 60,
    },
    realLife: 'In your next conversation, use at least two listening signals and one empathy phrase. Notice how the other person responds.',
    reviewIds: ['en-w06-l4-p1', 'en-w02-l3-p3'],
    english: {
      examples: [
        { weak: 'Yeah yeah yeah yeah.', better: 'I see. That makes sense.', note: 'Varied signals sound more engaged.' },
        { weak: '(silence while someone shares bad news)', better: 'That must have been difficult.', note: 'Acknowledge feelings.' },
        { weak: 'Why? Why? Tell me why.', better: 'Really? How come?', note: 'Curious, not demanding.' },
      ],
      readAloud:
        "I see. / So the buyers loved the house / but the bank was slow. / That must have been stressful. / That makes sense / why they asked for more time. / Go on.",
      rewrite: {
        original: 'Yeah, yeah, okay, yeah, I know, I know, yeah, so anyway, me, I also…',
        sample: "I see. That must have been difficult. What happened next?",
      },
    },
  },
  {
    ...META,
    id: 'en-w10-l2',
    week: 10,
    order: 47,
    level: 'upper-intermediate',
    topic: 'Listening and clarifying',
    title: 'Paraphrasing to check understanding',
    objective: 'Repeat the main point in your own words to confirm you understood.',
    minutes: 13,
    prerequisites: ['en-w10-l1'],
    explanation:
      "Paraphrasing means saying the other person's main point in your own words. It shows respect, catches misunderstandings early, and gives you time to think before you reply. Keep it short — one sentence — and end with a check such as 'Is that right?'.",
    vocab: [
      {
        id: 'en-w10-l2-p1',
        target: "So what you're saying is …",
        meaning: "Repeats someone's main point in your words.",
        example: { target: "So what you're saying is the budget is fixed, but the timing is flexible?", meaning: 'Paraphrasing.' },
      },
      {
        id: 'en-w10-l2-p2',
        target: 'In other words, …',
        meaning: 'Restates an idea more simply.',
        example: { target: 'In other words, we need fewer posts but better ones.', meaning: 'Simplifying.' },
      },
      {
        id: 'en-w10-l2-p3',
        target: 'If I understand correctly, …',
        meaning: 'A polite, careful way to paraphrase.',
        example: { target: 'If I understand correctly, you want to move before September.', meaning: 'Careful check.' },
        register: 'formal',
      },
      {
        id: 'en-w10-l2-p4',
        target: 'So your main concern is …',
        meaning: 'Identifies the central worry.',
        example: { target: 'So your main concern is the noise from the main road?', meaning: 'Naming a concern.' },
      },
      {
        id: 'en-w10-l2-p5',
        target: 'Is that right?',
        meaning: 'Checks your paraphrase.',
        example: { target: 'You need three bedrooms and a garden. Is that right?', meaning: 'Checking.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w10-l2-q1',
        prompt: 'Client: "We love the area, but with two kids, we really can\'t manage without a second bathroom." Best paraphrase?',
        options: [
          "So you don't like the area?",
          'So your main concern is having a second bathroom for the family. Is that right?',
          'So you have two kids.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w10-l2-q2',
        prompt: 'Complete: "In other ___, the deadline is not flexible."',
        answers: ['words'],
      },
      {
        kind: 'typed',
        id: 'en-w10-l2-q3',
        prompt: 'Complete: "If I understand ___, you prefer the morning slot."',
        answers: ['correctly', 'rightly'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w10-l2-q4',
        prompt: 'Paraphrase this in one sentence: "Honestly, the videos look great, but they\'re coming in too late for us to approve them before the weekend."',
        modelAnswer: "So what you're saying is the quality is good, but we need to deliver earlier so you can approve before the weekend. Is that right?",
      },
    ],
    speaking: {
      prompt: 'Listen to someone (a podcast, a colleague, a video) for about a minute. Pause and paraphrase their main point in one or two sentences. Repeat three times with different clips. About 90 seconds in total.',
      seconds: 90,
    },
    realLife: 'In your next meeting, paraphrase one important point before responding: "So what you\'re saying is…".',
    reviewIds: ['en-w10-l1-p2', 'en-w06-l1-p1', 'en-w07-l5-p1'],
    english: {
      examples: [
        { weak: 'Okay, yes, I understand everything.', better: "So what you're saying is you want the video by Thursday. Is that right?", note: 'Show what you understood.' },
        { weak: 'So you said, the client said that she said that…', better: 'In other words, the client wants a different photographer.', note: 'Short paraphrase, not a word-for-word replay.' },
        { weak: 'You are worried, yes?', better: 'So your main concern is the travel time?', note: 'Name the specific concern.' },
      ],
      readAloud:
        "If I understand correctly, / you like the apartment / but the price is above your budget. / In other words, / you'd consider it / if the seller lowers the price. / Is that right?",
      rewrite: {
        original: 'Okay, so, like, you are saying, you know, the thing about the videos, the time thing, they are late and stuff, yes?',
        sample: "So what you're saying is the videos are arriving too late. Is that right?",
      },
    },
  },
  {
    ...META,
    id: 'en-w10-l3',
    week: 10,
    order: 48,
    level: 'upper-intermediate',
    topic: 'Listening and clarifying',
    title: 'Asking clarification questions',
    objective: 'Ask for clarification calmly when something is unclear or vague.',
    minutes: 12,
    prerequisites: ['en-w10-l2'],
    explanation:
      "When something is unclear, asking is always better than guessing. Clarification questions can target a word ('What do you mean by…?'), ask for an example, or check a detail ('Just to clarify…'). Asking good questions is a sign of professionalism, and native speakers ask them all the time.",
    vocab: [
      {
        id: 'en-w10-l3-p1',
        target: 'What do you mean by …?',
        meaning: 'Asks about a specific word or idea.',
        example: { target: "What do you mean by 'more premium'?", meaning: 'Clarifying a word.' },
      },
      {
        id: 'en-w10-l3-p2',
        target: 'Could you give me an example?',
        meaning: 'Asks for a concrete case to understand better.',
        example: { target: 'You want a warmer tone. Could you give me an example?', meaning: 'Asking for an example.' },
      },
      {
        id: 'en-w10-l3-p3',
        target: 'Just to clarify, …?',
        meaning: 'Checks a specific detail.',
        example: { target: 'Just to clarify, is the deadline Friday morning or Friday evening?', meaning: 'Checking detail.' },
      },
      {
        id: 'en-w10-l3-p4',
        target: 'When you say …, do you mean …?',
        meaning: 'Offers your interpretation for confirmation.',
        example: { target: "When you say 'soon', do you mean this week?", meaning: 'Checking interpretation.' },
      },
      {
        id: 'en-w10-l3-p5',
        target: "Sorry, I didn't quite catch that.",
        meaning: 'Says you did not hear or understand something.',
        example: { target: "Sorry, I didn't quite catch that. Could you say the address again?", meaning: 'Asking again.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w10-l3-q1',
        prompt: 'Your manager says, "Make the video pop more." What is the best question?',
        options: ['Okay! (and guess)', "When you say 'pop', do you mean brighter colours or faster editing?", 'What?'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w10-l3-q2',
        prompt: 'Complete: "Just to ___, the meeting is online, not in the office?"',
        answers: ['clarify', 'confirm', 'check'],
      },
      {
        kind: 'typed',
        id: 'en-w10-l3-q3',
        prompt: 'Complete: "Sorry, I didn\'t quite ___ that."',
        answers: ['catch', 'get', 'hear'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w10-l3-q4',
        prompt: 'A client says: "I want something modern, not too expensive, in a good area." Write three clarification questions.',
        modelAnswer: "What do you mean by 'modern' — a new building, or a renovated interior? When you say 'not too expensive', do you have a budget range in mind? Could you give me an example of an area you like?",
      },
    ],
    speaking: {
      prompt: 'Imagine a client gives you a vague request: "I need a nice place, soon, near things." Ask five different clarification questions aloud, then summarise what you would need to know (about 60–90 seconds).',
      seconds: 90,
    },
    realLife: 'This week, when you hear a vague word ("soon", "better", "cheap"), ask "When you say…, do you mean…?".',
    reviewIds: ['en-w08-l4-p3', 'en-w10-l2-p5', 'en-w06-l4-p3'],
    english: {
      examples: [
        { weak: 'Huh?', better: "Sorry, I didn't quite catch that.", note: 'Polite and clear.' },
        { weak: '(nods, but does not understand)', better: 'Could you give me an example?', note: 'Asking avoids mistakes later.' },
        { weak: 'Soon is when?', better: "When you say 'soon', do you mean this week or this month?", note: 'Offer options to make it easy to answer.' },
      ],
      readAloud:
        "Sorry, / I didn't quite catch that. / When you say 'a bigger space', / do you mean more bedrooms / or a larger living room? / Just to clarify, / is your budget the same?",
      rewrite: {
        original: 'Sorry, um, what, like, the thing you said, I didn\'t, you know, get it, the modern stuff, what is it, like?',
        sample: "Sorry, I didn't quite understand. What do you mean by 'modern'?",
      },
    },
  },
  {
    ...META,
    id: 'en-w10-l4',
    week: 10,
    order: 49,
    level: 'upper-intermediate',
    topic: 'Listening and clarifying',
    title: 'Handling misunderstandings calmly',
    objective: 'Notice and repair a misunderstanding without blame.',
    minutes: 14,
    prerequisites: ['en-w10-l3'],
    explanation:
      "Misunderstandings are normal in any language. The goal is to fix them quickly without blaming anyone. Name the issue neutrally ('I think there's been a misunderstanding'), take responsibility for your part if appropriate ('I wasn't clear'), restate what you meant, and confirm the shared understanding.",
    vocab: [
      {
        id: 'en-w10-l4-p1',
        target: "I think there's been a misunderstanding.",
        meaning: 'Names the problem neutrally, without blame.',
        example: { target: "I think there's been a misunderstanding about the date.", meaning: 'Naming the issue.' },
      },
      {
        id: 'en-w10-l4-p2',
        target: "Sorry, I wasn't clear. What I meant was …",
        meaning: 'Takes responsibility and restates.',
        example: { target: "Sorry, I wasn't clear. What I meant was the 15th of next month.", meaning: 'Repairing.' },
      },
      {
        id: 'en-w10-l4-p3',
        target: "Let me check I've got this right.",
        meaning: 'Introduces a summary to confirm understanding.',
        example: { target: "Let me check I've got this right: you need the photos, not the video?", meaning: 'Checking.' },
      },
      {
        id: 'en-w10-l4-p4',
        target: "Let's make sure we're on the same page.",
        meaning: 'Suggests confirming shared understanding.',
        example: { target: "Before we finish, let's make sure we're on the same page about the budget.", meaning: 'Aligning.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w10-l4-q1',
        prompt: 'A client arrives on the wrong day. Which response is calm and blame-free?',
        options: [
          'You came on the wrong day. That is your mistake.',
          "I think there's been a misunderstanding about the date. Let me check what we can do today.",
          'Oh no, oh no, this is terrible.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w10-l4-q2',
        prompt: 'Complete: "Let\'s make sure we\'re on the same ___."',
        answers: ['page'],
      },
      {
        kind: 'typed',
        id: 'en-w10-l4-q3',
        prompt: 'Complete: "Sorry, I wasn\'t clear. What I ___ was Tuesday, not Thursday."',
        answers: ['meant'],
      },
    ],
    roleplay: [
      {
        id: 'en-w10-l4-n1',
        speaker: 'Designer',
        target: "Here are the ten Instagram graphics you asked for!",
        meaning: 'The designer delivered the wrong format — you asked for Facebook video thumbnails.',
        choices: [
          {
            text: "Thank you for these. I think there's been a misunderstanding — I needed thumbnails for Facebook videos.",
            meaning: 'Thanks, then names the issue neutrally.',
            next: 'en-w10-l4-n2',
            ok: true,
            feedback: 'Polite, clear and blame-free.',
          },
          {
            text: 'These are wrong. I never asked for this.',
            meaning: 'Blames.',
            next: 'en-w10-l4-n2',
            ok: false,
            feedback: 'Blame makes the conversation harder. Name the misunderstanding neutrally.',
          },
        ],
      },
      {
        id: 'en-w10-l4-n2',
        speaker: 'Designer',
        target: "Oh! Your message said 'graphics for social media'. I thought you meant Instagram.",
        meaning: 'The designer explains their understanding.',
        choices: [
          {
            text: "That makes sense — sorry, I wasn't clear. What I meant was thumbnails for our Facebook video channel.",
            meaning: 'Accepts responsibility and restates.',
            next: 'en-w10-l4-n3',
            ok: true,
            feedback: 'Taking your share of responsibility keeps the relationship strong.',
          },
          {
            text: 'Well, social media means Facebook, obviously.',
            meaning: 'Defensive.',
            next: 'en-w10-l4-n3',
            ok: false,
            feedback: 'The message was ambiguous. Acknowledge it and restate clearly.',
          },
        ],
      },
      {
        id: 'en-w10-l4-n3',
        speaker: 'Designer',
        target: "No problem. I can adapt them. What size do you need?",
        meaning: 'The designer offers to fix it.',
        choices: [
          {
            text: "Thank you! Landscape, 1280 by 720. Let me check I've got this right: ten thumbnails, landscape, by Thursday?",
            meaning: 'Specific details and a confirmation.',
            next: 'en-w10-l4-n4',
            ok: true,
            feedback: 'Specific and confirmed — the misunderstanding will not repeat.',
          },
          {
            text: 'Just the normal size, you know.',
            meaning: 'Vague again.',
            next: 'en-w10-l4-n4',
            ok: false,
            feedback: 'Vague instructions caused the first problem. Be specific now.',
          },
        ],
      },
      {
        id: 'en-w10-l4-n4',
        speaker: 'Designer',
        target: 'Yes, Thursday works.',
        meaning: 'The designer confirms.',
        choices: [
          {
            text: "Perfect. I'll send a written brief right now so we're on the same page. Thanks for being flexible.",
            meaning: 'Follow-up in writing and thanks.',
            next: null,
            ok: true,
            feedback: 'Excellent repair: clear, appreciative and documented.',
          },
          {
            text: 'Okay. Don\'t get it wrong again.',
            meaning: 'Unfriendly.',
            next: null,
            ok: false,
            feedback: 'End positively. The misunderstanding was shared.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Describe a misunderstanding you experienced (or imagine one) for 60–90 seconds. Then say aloud how you could repair it using at least three phrases from this lesson.',
      seconds: 90,
    },
    realLife: 'After your next important request, add one sentence that removes possible confusion (date, format, size or audience).',
    reviewIds: ['en-w10-l3-p4', 'en-w10-l2-p1', 'en-w01-l3-p4'],
    english: {
      examples: [
        { weak: 'You did it wrong.', better: "I think there's been a misunderstanding.", note: 'Neutral language solves problems faster.' },
        { weak: 'No, no, I said Tuesday, listen.', better: "Sorry, I wasn't clear. What I meant was Tuesday.", note: 'Take your share of responsibility.' },
        { weak: 'Okay, fine, whatever.', better: "Let's make sure we're on the same page: Tuesday at 10, online.", note: 'Confirm to prevent repeats.' },
      ],
      readAloud:
        "I think there's been a misunderstanding. / Sorry, / I wasn't clear. / What I meant was / the brochure, / not the website. / Let me check I've got this right: / you'll send the draft by Monday?",
      rewrite: {
        original: 'No, no, like, that is not what I, you know, said, I said the other thing, the brochure, so, um, you did the wrong stuff, basically.',
        sample: "I think there's been a misunderstanding. What I meant was the brochure, not the website. Sorry I wasn't clearer.",
      },
    },
  },
  {
    ...META,
    id: 'en-w10-l5',
    week: 10,
    order: 50,
    level: 'upper-intermediate',
    topic: 'Listening and clarifying',
    title: 'Understanding a client\'s needs',
    objective: "Lead a needs conversation: ask, listen, paraphrase and summarise.",
    minutes: 14,
    prerequisites: ['en-w10-l4'],
    explanation:
      "This review lesson puts listening skills together. In a needs conversation — with a buyer, a business owner or a colleague — your job is mostly to ask and listen. Start with an open question, use listening signals, clarify vague words, paraphrase key points and finish with a summary. Speaking less can make you sound more confident.",
    vocab: [
      {
        id: 'en-w10-l5-p1',
        target: "Tell me a bit about what you're looking for.",
        meaning: 'An open question that starts a needs conversation.',
        example: { target: "Thanks for coming in. Tell me a bit about what you're looking for.", meaning: 'Opening.' },
      },
      {
        id: 'en-w10-l5-p2',
        target: 'What matters most to you?',
        meaning: 'Finds the top priority.',
        example: { target: 'Of everything you mentioned, what matters most to you?', meaning: 'Priority.' },
      },
      {
        id: 'en-w10-l5-p3',
        target: 'Let me make sure I have everything: …',
        meaning: 'Introduces a final summary of needs.',
        example: { target: 'Let me make sure I have everything: three bedrooms, a garden, near a school.', meaning: 'Summary.' },
      },
      {
        id: 'en-w10-l5-p4',
        target: "Is there anything I haven't asked about?",
        meaning: 'Gives the other person space to add missing points.',
        example: { target: "Is there anything I haven't asked about that's important to you?", meaning: 'Final check.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w10-l5-q1',
        prompt: 'What should you do most in a needs conversation?',
        options: ['Talk about yourself', 'Ask and listen', 'Recommend immediately'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w10-l5-q2',
        prompt: 'Complete: "What ___ most to you?"',
        answers: ['matters'],
      },
      {
        kind: 'match',
        id: 'en-w10-l5-q3',
        prompt: 'Put the conversation steps in order by matching them to a phrase.',
        pairs: [
          { left: '1. Open', right: "Tell me a bit about what you're looking for." },
          { left: '2. Prioritise', right: 'What matters most to you?' },
          { left: '3. Summarise', right: 'Let me make sure I have everything: …' },
          { left: '4. Final check', right: "Is there anything I haven't asked about?" },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w10-l5-q4',
        prompt: 'A business owner says they want "more customers from social media, but on a small budget, and quickly". Write a short needs conversation: two clarification questions, a paraphrase and a summary.',
        modelAnswer: "When you say 'quickly', do you mean within a month? And roughly what budget do you have in mind? … So what you're saying is you'd like more local enquiries within a month, on a modest budget. Let me make sure I have everything: local customers, one month, a small budget, mainly through Facebook. Is there anything I haven't asked about?",
      },
    ],
    speaking: {
      prompt: 'Role-play both sides of a 90–120 second needs conversation with a home-buyer or a small business owner. Use an open question, two listening signals, one clarification question, a paraphrase and a final summary.',
      seconds: 120,
    },
    realLife: 'In your next conversation with a client or colleague, aim to listen more than you speak, and finish with a one-sentence summary.',
    reviewIds: ['en-w10-l1-p1', 'en-w10-l2-p4', 'en-w10-l3-p2', 'en-w07-l4-p4'],
    english: {
      examples: [
        { weak: 'So, I will tell you about our 50 properties now…', better: "Tell me a bit about what you're looking for.", note: 'Ask before you present.' },
        { weak: 'You want everything, okay.', better: 'What matters most to you?', note: 'Help the person prioritise.' },
        { weak: 'Okay, bye, I will call.', better: 'Let me make sure I have everything… Is there anything I haven\'t asked about?', note: 'Summarise and check.' },
      ],
      readAloud:
        "Tell me a bit about what you're looking for. / I see. / That makes sense. / Of everything you mentioned, / what matters most to you? / Let me make sure I have everything: / two bedrooms, / a balcony, / and a short walk to the metro.",
      rewrite: {
        original: 'So, um, you want, like, a house, and, you know, things, a garden and stuff, and near the school maybe, and, um, okay, is that all, or…?',
        sample: "So you're looking for a house with a garden, close to a school. Is there anything else that's important to you?",
      },
    },
  },
];
