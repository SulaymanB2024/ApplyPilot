"""Exact first-party public-query guard. No network or application imports."""
import hashlib
import json
import re
from urllib.parse import parse_qsl, urlsplit

TOKEN = re.compile(r'(?:\s+|,+|#[^\r\n]*)|(?:"(?:[^"\\\r\n]|\\.)*")|(?:\.\.\.|[_A-Za-z][_0-9A-Za-z]*|-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?|[!$():=@\[\]{|}])')


def graphql_tokens(query):
    if not isinstance(query, str) or len(query) > 250000:
        return None
    result = []
    offset = 0
    while offset < len(query):
        match = TOKEN.match(query, offset)
        if not match:
            return None
        value = match.group()
        offset = match.end()
        if value[0].isspace() or value[0] in ',#':
            continue
        if value.startswith('"'):
            try:
                value = json.dumps(json.loads(value), ensure_ascii=True)
            except (ValueError, TypeError):
                return None
        result.append(value)
    return result


def token_digest(tokens):
    return hashlib.sha256(json.dumps(tokens, ensure_ascii=True, separators=(',', ':')).encode()).hexdigest()


def render_public_ast(node):
    """Only for independently preparing the allowlist from public client ASTs."""
    kind = node['kind']
    render = render_public_ast
    many = lambda key, separator=' ': separator.join(render(x) for x in node.get(key, []))
    parens = lambda key: '(' + many(key) + ')' if node.get(key) else ''
    if kind == 'Document':
        return many('definitions')
    if kind == 'Name':
        return node['value']
    if kind == 'OperationDefinition':
        if node['operation'] != 'query':
            raise ValueError('Only query ASTs may be approved')
        return 'query ' + render(node['name']) + parens('variableDefinitions') + ' ' + many('directives') + ' ' + render(node['selectionSet'])
    if kind == 'VariableDefinition':
        return render(node['variable']) + ':' + render(node['type']) + ('=' + render(node['defaultValue']) if node.get('defaultValue') else '') + ' ' + many('directives')
    if kind == 'Variable':
        return '$' + render(node['name'])
    if kind == 'NamedType':
        return render(node['name'])
    if kind == 'NonNullType':
        return render(node['type']) + '!'
    if kind == 'ListType':
        return '[' + render(node['type']) + ']'
    if kind == 'SelectionSet':
        return '{' + many('selections') + '}'
    if kind == 'Field':
        return (render(node['alias']) + ':' if node.get('alias') else '') + render(node['name']) + parens('arguments') + ' ' + many('directives') + (' ' + render(node['selectionSet']) if node.get('selectionSet') else '')
    if kind in ('Argument', 'ObjectField'):
        return render(node['name']) + ':' + render(node['value'])
    if kind == 'FragmentDefinition':
        return 'fragment ' + render(node['name']) + ' on ' + render(node['typeCondition']) + ' ' + many('directives') + ' ' + render(node['selectionSet'])
    if kind == 'FragmentSpread':
        return '...' + render(node['name']) + ' ' + many('directives')
    if kind == 'InlineFragment':
        return '...' + (' on ' + render(node['typeCondition']) if node.get('typeCondition') else '') + ' ' + many('directives') + ' ' + render(node['selectionSet'])
    if kind == 'Directive':
        return '@' + render(node['name']) + parens('arguments')
    if kind == 'StringValue':
        return json.dumps(node['value'], ensure_ascii=True)
    if kind in ('IntValue', 'FloatValue', 'EnumValue'):
        return str(node['value'])
    if kind == 'BooleanValue':
        return 'true' if node['value'] else 'false'
    if kind == 'NullValue':
        return 'null'
    if kind == 'ListValue':
        return '[' + many('values') + ']'
    if kind == 'ObjectValue':
        return '{' + many('fields') + '}'
    raise ValueError('Unknown public AST node kind')


def strict_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key')
        result[key] = value
    return result


def allowed_bootstrap(method, request_url, content_type, post_data, fixed_url, allowlist):
    """Return the proved operation name, or None. Never synthesize a request."""
    if method != 'POST' or content_type.split(';', 1)[0].strip().lower() != 'application/json':
        return None
    try:
        fixed = urlsplit(fixed_url)
        target = urlsplit(request_url)
        if (fixed.hostname != 'jobs.ashbyhq.com' or target.scheme != 'https'
                or target.netloc != 'jobs.ashbyhq.com' or target.path != '/api/non-user-graphql'
                or target.fragment or not isinstance(post_data, str) or len(post_data) > 300000):
            return None
        body = json.loads(post_data, object_pairs_hook=strict_pairs)
        if not isinstance(body, dict) or set(body) != {'operationName', 'query', 'variables'}:
            return None
        operation = body['operationName']
        if operation not in allowlist['operations']:
            return None
        if parse_qsl(target.query, keep_blank_values=True, strict_parsing=True) != [('op', operation)]:
            return None
        tokens = graphql_tokens(body['query'])
        if tokens is None or tokens != allowlist['operations'][operation]['tokens']:
            return None
        parts = [part for part in fixed.path.split('/') if part]
        if len(parts) not in (2, 3) or (len(parts) == 3 and parts[2] != 'application'):
            return None
        variables = body['variables']
        if not isinstance(variables, dict) or variables.get('organizationHostedJobsPageName') != parts[0]:
            return None
        if operation == 'ApiJobPosting':
            if set(variables) != {'organizationHostedJobsPageName', 'jobPostingId'} or variables['jobPostingId'] != parts[1]:
                return None
        elif operation == 'ApiOrganizationFromHostedJobsPageName':
            if set(variables) != {'organizationHostedJobsPageName', 'searchContext'} or variables['searchContext'] not in (None, 'JobPosting'):
                return None
        else:
            return None
        return operation
    except (ValueError, TypeError, KeyError, AttributeError):
        return None
