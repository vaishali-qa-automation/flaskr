import os
import tempfile
import unittest

import flaskr


class CommentsTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, flaskr.app.config['DATABASE'] = tempfile.mkstemp()
        flaskr.app.testing = True
        self.app = flaskr.app.test_client()
        with flaskr.app.app_context():
            flaskr.init_db()

    def tearDown(self):
        os.close(self.db_fd)
        os.unlink(flaskr.app.config['DATABASE'])

    def login(self, username='admin', password='default'):
        return self.app.post('/login', data=dict(
            username=username, password=password), follow_redirects=True)

    def logout(self):
        return self.app.get('/logout', follow_redirects=True)

    def add_entry(self, title='Post', text='Body'):
        self.login()
        self.app.post('/add', data=dict(title=title, text=text))
        self.logout()
        with flaskr.app.app_context():
            return flaskr.get_db().execute(
                'SELECT max(id) FROM entries').fetchone()[0]

    def insert_comment(self, entry_id, author, body, created_at):
        with flaskr.app.app_context():
            db = flaskr.get_db()
            db.execute('INSERT INTO comments (entry_id, author, body, '
                       'created_at) VALUES (?, ?, ?, ?)',
                       [entry_id, author, body, created_at])
            db.commit()

    def test_entry_page_without_comments(self):
        entry_id = self.add_entry()
        rv = self.app.get('/entry/%d' % entry_id)
        assert rv.status_code == 200
        assert b'No comments yet' in rv.data

    def test_entry_page_unknown_entry_is_404(self):
        assert self.app.get('/entry/999').status_code == 404

    def test_index_links_to_entry_page(self):
        entry_id = self.add_entry()
        rv = self.app.get('/')
        assert ('/entry/%d' % entry_id).encode() in rv.data

    def test_comments_oldest_first_with_author_and_timestamp(self):
        entry_id = self.add_entry()
        self.insert_comment(entry_id, 'carol', 'second', '2026-01-02 10:00:00')
        self.insert_comment(entry_id, 'alice', 'first', '2026-01-01 09:30:00')
        self.insert_comment(entry_id, 'bob', 'third', '2026-01-02 10:00:00')
        data = self.app.get('/entry/%d' % entry_id).data.decode()
        assert data.index('first') < data.index('second') < data.index('third')
        assert 'alice' in data and '2026-01-01 09:30:00' in data

    def test_comment_body_is_escaped_and_scoped_to_entry(self):
        entry_id = self.add_entry()
        other_id = self.add_entry(title='Other')
        self.insert_comment(entry_id, 'alice', '<script>x</script>',
                            '2026-01-01 09:30:00')
        data = self.app.get('/entry/%d' % entry_id).data
        assert b'&lt;script&gt;x&lt;/script&gt;' in data
        assert b'<script>' not in data
        assert b'No comments yet' in self.app.get('/entry/%d' % other_id).data

    def test_comments_table_exists(self):
        with flaskr.app.app_context():
            cols = [r['name'] for r in flaskr.get_db().execute(
                'PRAGMA table_info(comments)')]
        assert cols == ['id', 'entry_id', 'author', 'body', 'created_at']


if __name__ == '__main__':
    unittest.main()
