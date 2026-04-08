import { useMutation } from '@tanstack/react-query'
import { type FormEvent, useMemo, useState } from 'react'
import { aiApi } from '../../lib/api'
import { useAuth } from '../../lib/auth'
import { ApiError } from '../../lib/http'
import { Button } from './Button'
import { Notice } from './Notice'
import { Panel } from './Panel'

export function AiAssistantPanel({
  title,
  description,
  initialQuestion = '',
  bookId,
  compact = false,
}: {
  title: string
  description: string
  initialQuestion?: string
  bookId?: number
  compact?: boolean
}) {
  const { account, token } = useAuth()
  const [question, setQuestion] = useState(initialQuestion)
  const [error, setError] = useState<string | null>(null)

  const suggestions = useMemo(() => {
    if (bookId) {
      return [
        'Cuốn sách này phù hợp với ai?',
        'Tóm tắt nhanh nội dung nổi bật của sách này.',
        'Điểm mạnh của cuốn này so với sách cùng nhóm là gì?',
      ]
    }
    return [
      'Tôi nên đọc sách nào để bắt đầu học Django?',
      'Có sách nào được đánh giá tốt trong catalog hiện tại không?',
      'Nếu thích software architecture thì nên xem những cuốn nào?',
    ]
  }, [bookId])

  const askMutation = useMutation({
    mutationFn: () =>
      aiApi.ask(
        {
          question,
          customer_id: account?.role === 'CUSTOMER' ? account.profile_id ?? undefined : undefined,
          book_id: bookId,
        },
        token,
      ),
    onSuccess: () => {
      setError(null)
    },
    onError: (mutationError) => {
      setError(
        mutationError instanceof ApiError
          ? mutationError.message
          : 'Không thể lấy phản hồi từ trợ lý AI.',
      )
    },
  })

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError(null)
    try {
      await askMutation.mutateAsync()
    } catch {
      // Error state is handled by onError to keep the UI consistent.
    }
  }

  return (
    <Panel
      className={`overflow-hidden border border-outline/15 text-white ${
        compact
          ? 'bg-forest/95 p-5 md:p-6'
          : 'bg-forest px-6 py-7 md:px-8 md:py-8'
      }`}
    >
      <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/80">
        AI Assistant
      </p>
      <h2 className={`mt-2 font-headline font-bold ${compact ? 'text-2xl' : 'text-3xl'}`}>
        {title}
      </h2>
      <p className={`text-white/74 ${compact ? 'mt-2 text-sm leading-6' : 'mt-3 text-sm leading-7'}`}>
        {description}
      </p>

      <form className={compact ? 'mt-5 space-y-3' : 'mt-6 space-y-4'} onSubmit={handleSubmit}>
        <textarea
          className={`w-full rounded-pane border border-white/10 bg-white/10 px-4 py-3 text-white outline-none transition placeholder:text-white/45 focus:border-amber/60 ${
            compact ? 'min-h-24 text-sm' : 'min-h-32'
          }`}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Đặt câu hỏi về sách, nhu cầu đọc, hoặc nhờ hệ thống gợi ý..."
          required
          value={question}
        />
        <div className="flex flex-wrap gap-2">
          {suggestions.map((suggestion) => (
            <button
              className={`rounded-full border border-white/10 font-semibold text-white/80 transition hover:border-amber/50 hover:text-white ${
                compact ? 'px-3 py-1 text-[11px]' : 'px-3 py-1 text-xs'
              }`}
              key={suggestion}
              onClick={() => setQuestion(suggestion)}
              type="button"
            >
              {suggestion}
            </button>
          ))}
        </div>
        <Button className="w-full bg-walnut hover:bg-walnut/90" disabled={askMutation.isPending} type="submit">
          {askMutation.isPending ? 'Đang truy vấn...' : 'Hỏi trợ lý AI'}
        </Button>
      </form>

      {error && (
        <Notice
          className="mt-4 border-white/10 bg-white/5 text-white"
          description={error}
          title="Yêu cầu AI thất bại"
          tone="danger"
        />
      )}

      {askMutation.data && (
        <div
          className={`space-y-4 rounded-pane border border-white/10 bg-white/5 ${
            compact ? 'mt-5 p-4' : 'mt-6 p-5'
          }`}
        >
          <div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-[0.22em] text-amber/75">
            <span>Grounded Answer</span>
            {askMutation.data.model_used && <span>{askMutation.data.model_used}</span>}
            {askMutation.data.fallback_used && <span>Fallback</span>}
          </div>
          <p className="whitespace-pre-line text-sm leading-7 text-white/86">
            {askMutation.data.answer}
          </p>
          {askMutation.data.sources.length > 0 && (
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
                Sources
              </p>
              <div className="mt-3 space-y-3">
                {askMutation.data.sources.slice(0, 3).map((source) => (
                  <article
                    className="rounded-pane border border-white/10 bg-black/10 p-4"
                    key={`${source.book_id}-${source.title}`}
                  >
                    <p className="font-semibold text-white">{source.title}</p>
                    <p className="mt-1 text-xs text-white/65">
                      {source.author} · {source.category_name || 'General'} · {source.average_rating.toFixed(1)}/5
                    </p>
                    <p className="mt-2 text-sm leading-6 text-white/74">
                      {source.summary || 'Chưa có tóm tắt biên tập cho tựa sách này.'}
                    </p>
                  </article>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </Panel>
  )
}
