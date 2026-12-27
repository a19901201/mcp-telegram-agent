"""Split Telegram HTML and legacy Markdown at grapheme boundaries."""

import regex


_HTML = regex.compile(r'''</?([a-zA-Z0-9-]+)(?:\s+(?:"[^"]*"|'[^']*'|[^>"'])*)?>|&(?:#\d+|#x[\da-fA-F]+|\w+);|\X''')
_MARKDOWN = regex.compile(r'\\[_*`\[]|```[\w+-]*\n|```|`|\*|_|\[[^\]\n]*\]\([^\n)]*\)|\X')


def _tokens(text, mode):
    if mode == 'Plain':
        for token in regex.finditer(r'\X', text):
            yield token[0], ()
        return
    html = mode == 'HTML'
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
    prefix = ''
    used = 0
    for token, stack in _tokens(text, mode):
        closing = ''.join(pair[1] for pair in reversed(stack))
        while used + len(token) + len(closing) > limit:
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
            # Carry opening markers with their content to avoid empty spans.
            while cut and len(pending[cut-1][1]) > (len(pending[cut-2][1]) if cut > 1 else 0):
                if pending[cut-1][0] != pending[cut-1][1][-1][0]:
                    break
                cut -= 1
            if not cut:
                raise ValueError('A formatted element exceeds the Telegram limit')
            active = pending[cut-1][1]
            suffix = ''.join(pair[1] for pair in reversed(active))
            part = prefix + ''.join(t for t, _ in pending[:cut]) + suffix
            if part.strip():
                pieces.append(part)
            prefix = ''.join(pair[0] for pair in active)
            pending = pending[cut:]
            used = len(prefix) + sum(len(t) for t, _ in pending)
        pending.append((token, stack))
        used += len(token)
    tail = prefix + ''.join(t for t, _ in pending)
    if tail.strip():
        pieces.append(tail)
    if not pieces:
        raise ValueError('Cannot send a whitespace-only segment')
    if numbered and len(pieces) > 1:
        left = r'\[' if mode == 'Markdown' else '['
        pieces = [f'{left}{i}/{len(pieces)}] {part}' for i, part in enumerate(pieces, 1)]
    return pieces
