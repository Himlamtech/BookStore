const TECH_BOOK_IMAGES = [
  'https://unsplash.com/photos/GkpMxwQ_ZeA/download?force=true&w=1200',
  'https://unsplash.com/photos/dTmj5aXbKp4/download?force=true&w=1200',
  'https://unsplash.com/photos/HNjWq8WPyoY/download?force=true&w=1200',
  'https://unsplash.com/photos/J7vp4RK-FPY/download?force=true&w=1200',
] as const

const STUDY_BOOK_IMAGES = [
  'https://unsplash.com/photos/qPyHdxuVAz0/download?force=true&w=1200',
  'https://unsplash.com/photos/A4bTUtLuXgE/download?force=true&w=1200',
  'https://unsplash.com/photos/2l9gPav_Ccs/download?force=true&w=1200',
] as const

const FICTION_BOOK_IMAGES = [
  'https://unsplash.com/photos/LLo6WmfeGEs/download?force=true&w=1200',
  'https://unsplash.com/photos/CceR8FOXb_w/download?force=true&w=1200',
  'https://unsplash.com/photos/PomY19jWcsk/download?force=true&w=1200',
] as const

export const customerDashboardHeroImage =
  'https://unsplash.com/photos/W1dJQNnEp1o/download?force=true&w=1600'

const hashString = (value: string): number => {
  let hash = 0

  for (const character of value) {
    hash = (hash << 5) - hash + character.charCodeAt(0)
    hash |= 0
  }

  return Math.abs(hash)
}

export const getBookCoverImage = (title: string, author?: string): string => {
  const seed = `${title.trim().toLowerCase()}::${author?.trim().toLowerCase() ?? ''}`
  const normalizedSeed = seed.normalize('NFKC')
  const techKeywords = [
    'architecture',
    'domain',
    'design',
    'microservice',
    'software',
    'system',
    'clean',
    'code',
    'programming',
    'developer',
    'api',
    'data',
    'python',
  ]
  const fictionKeywords = [
    'novel',
    'story',
    'fiction',
    'poem',
    'fairy',
    'tale',
    'adventure',
    'romance',
    'mystery',
    'fantasy',
    'children',
  ]

  const imageSet = techKeywords.some((keyword) => normalizedSeed.includes(keyword))
    ? TECH_BOOK_IMAGES
    : fictionKeywords.some((keyword) => normalizedSeed.includes(keyword))
      ? FICTION_BOOK_IMAGES
      : STUDY_BOOK_IMAGES
  const index = hashString(seed) % imageSet.length

  return imageSet[index]
}
