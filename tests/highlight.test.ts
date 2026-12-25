import { describe, expect, it } from 'vitest';
import { highlight, inline } from '../src/lib/highlight.ts';

describe('highlight', () => {
  it('escapes code before adding any markup', () => {
    const html = highlight('key: "<script>alert(1)</script>"', 'yaml');
    expect(html).toBe(
      '<span class="key">key</span>: &quot;&lt;script&gt;alert(1)&lt;/script&gt;&quot;'
    );
  });

  it('colours yaml keys, variables and comments', () => {
    expect(highlight('  port: ${PORT:-80}', 'yaml')).toBe(
      '<span class="key">  port</span>: <span class="var">${PORT:-80}</span>'
    );
    expect(highlight('# a comment: here', 'yaml')).toBe(
      '<span class="comment"># a comment: here</span>'
    );
  });

  it('colours the command and its flags but not dashes inside words', () => {
    expect(highlight('docker run -d my-app', 'shell')).toBe(
      '<span class="key">docker</span> run <span class="flag">-d</span> my-app'
    );
  });

  it('turns backticks into code and escapes the rest', () => {
    expect(inline('open `http://<host>` & go')).toBe(
      'open <code>http://&lt;host&gt;</code> &amp; go'
    );
  });

  it('keeps a flag or an arrow in one piece', () => {
    expect(inline('Run `openssl rand -hex 32` in A --> B-side')).toBe(
      'Run <code>openssl rand <span class="unsplit">-hex</span> 32</code> in A <span class="unsplit">--&gt;</span> B-side'
    );
  });

  it('only links to https pages', () => {
    expect(inline('[a <b>](https://example.com/?a=1&b=2)')).toBe(
      '<a href="https://example.com/?a=1&amp;b=2">a &lt;b&gt;</a>'
    );
    expect(inline('[a](javascript:alert)')).toBe('[a](javascript:alert)');
  });
});
