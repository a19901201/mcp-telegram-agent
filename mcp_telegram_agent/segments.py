"""Split Telegram HTML and legacy Markdown at grapheme boundaries."""

import regex


_HTML = regex.compile(r'''</?([a-zA-Z0-9-]+)(?:\s+(?:"[^"]*"|'[^']*'|[^>"'])*)?>|&(?:#\d+|#x[\da-fA-F]+|\w+);|\X''')
_MARKDOWN = regex.compile(r'\\[_*`\[]|```[\w+-]*\n|```|`|\*|_|\[[^\]\n]*\]\([^\n)]*\)|\X')


def _tokens(text, html):
    stack = []
    for match in (_HTML if html else _MARKDOWN).finditer(text):
        token = match[0]
        if html and match[1]:
            closing = f'</{match[1]}>'
            if token.startswith('</'):
                if not stack or stack[-1][1] != closing:
                    raise ValueError('Unbalanced HTML')
                stack.pop()
            else:
                stack.append((token, closing))
        elif not html and token.startswith(('`', '*', '_')):
            marker = token[:3] if token.startswith('```') else token[0]
            if stack and marker == stack[-1][1]:
                stack.pop()
            elif not stack:
                stack.append((token, marker))
        yield token, tuple(stack)
    if stack:
        raise ValueError('Unbalanced formatting; escape literal markup before sending')


def split_text(text, mode, numbered):
    if len(text) <= 4096:
        return [text]
    limit = 4096 - (2 * len(str(len(text))) + 5 if numbered else 0)
    pieces, pending = [], []
    prefix = suffix = ''
    used = 0
    for token, stack in _tokens(text, mode == 'HTML'):
        closing = ''.join(pair[1] for pair in reversed(stack))
        if used + len(token) + len(closing) > limit:
            if not pending:
                raise ValueError('A single formatted element exceeds the Telegram limit')
            cut = len(pending)
            for endings in (('\n\n',), ('\n',), ('.', '。', '!', '?', '！', '？'), (' ',)):
                found = next((i for i in range(cut, cut // 2, -1)
                              if (i > 1 and pending[i-2][0] == pending[i-1][0] == '\n'
                                  if endings == ('\n\n',) else pending[i-1][0].endswith(endings))), None)
                if found:
                    cut = found
                    break
            active = pending[cut-1][1]
            suffix = ''.join(pair[1] for pair in reversed(active))
            pieces.append(prefix + ''.join(t for t, _ in pending[:cut]) + suffix)
            prefix = ''.join(pair[0] for pair in active)
            pending = pending[cut:]
            used = len(prefix) + sum(len(t) for t, _ in pending)
            if used + len(token) + len(closing) > limit:
                raise ValueError('A formatted element exceeds the Telegram limit')
        pending.append((token, stack))
        used += len(token)
    pieces.append(prefix + ''.join(t for t, _ in pending))
    if any(not part.strip() for part in pieces):
        raise ValueError('Cannot send a whitespace-only segment')
    if numbered:
        left = '[' if mode == 'HTML' else r'\['
        pieces = [f'{left}{i}/{len(pieces)}] {part}' for i, part in enumerate(pieces, 1)]
    return pieces
