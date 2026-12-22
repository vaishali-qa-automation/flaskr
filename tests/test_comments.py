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

    def comment_count(self):
        with flaskr.app.app_context():
            return flaskr.get_db().execute(
                'SELECT count(*) FROM comments').fetchone()[0]

    def post_comment(self, entry_id, body):
        return self.app.post('/entry/%d/comments' % entry_id,
                             data=dict(body=body), follow_redirects=True)

    def test_authenticated_user_can_comment(self):
        entry_id = self.add_entry()
        self.login()
        rv = self.post_comment(entry_id, '  Nice post  ')
        assert b'Comment was successfully added' in rv.data
        assert b'Nice post' in rv.data
        assert b'<strong>admin</strong>' in rv.data
        assert self.comment_count() == 1

    def test_empty_and_whitespace_comments_rejected(self):
        entry_id = self.add_entry()
        self.login()
        for body in ('', '   \n\t '):
            rv = self.post_comment(entry_id, body)
            assert b'Comment cannot be empty' in rv.data
        assert self.comment_count() == 0

    def test_comment_length_limit(self):
        entry_id = self.add_entry()
        self.login()
        rv = self.post_comment(entry_id, 'x' * 1001)
        assert b'cannot be longer than 1000 characters' in rv.data
        assert self.comment_count() == 0
        self.post_comment(entry_id, 'x' * 1000)
        assert self.comment_count() == 1

    def test_anonymous_post_is_401_and_not_persisted(self):
        entry_id = self.add_entry()
        rv = self.post_comment(entry_id, 'hello')
        assert rv.status_code == 401
        assert self.comment_count() == 0

    def test_comment_on_unknown_entry_is_404(self):
        self.login()
        assert self.post_comment(999, 'hello').status_code == 404

    def delete_comment(self, entry_id, comment_id):
        return self.app.post(
            '/entry/%d/comments/%d/delete' % (entry_id, comment_id),
            follow_redirects=True)

    def first_comment_id(self):
        with flaskr.app.app_context():
            return flaskr.get_db().execute(
                'SELECT min(id) FROM comments').fetchone()[0]

    def test_author_can_delete_own_comment(self):
        entry_id = self.add_entry()
        self.login()
        self.post_comment(entry_id, 'to be removed')
        rv = self.delete_comment(entry_id, self.first_comment_id())
        assert b'Comment was deleted' in rv.data
        assert b'to be removed' not in rv.data
        assert self.comment_count() == 0

    def test_other_user_cannot_delete_comment(self):
        entry_id = self.add_entry()
        self.login()
        self.post_comment(entry_id, 'mine')
        self.logout()
        flaskr.app.config['USERNAME'] = 'bob'
        try:
            self.login('bob', 'default')
            rv = self.delete_comment(entry_id, self.first_comment_id())
        finally:
            flaskr.app.config['USERNAME'] = 'admin'
        assert rv.status_code == 403
        assert self.comment_count() == 1

    def test_anonymous_cannot_delete_comment(self):
        entry_id = self.add_entry()
        self.login()
        self.post_comment(entry_id, 'mine')
        self.logout()
        rv = self.delete_comment(entry_id, self.first_comment_id())
        assert rv.status_code == 401
        assert self.comment_count() == 1

    def test_delete_requires_matching_entry_and_existing_comment(self):
        entry_id = self.add_entry()
        other_id = self.add_entry(title='Other')
        self.login()
        self.post_comment(entry_id, 'mine')
        comment_id = self.first_comment_id()
        assert self.delete_comment(other_id, comment_id).status_code == 404
        assert self.delete_comment(entry_id, 999).status_code == 404
        assert self.comment_count() == 1

    def test_anonymous_sees_login_link_and_no_form(self):
        entry_id = self.add_entry()
        data = self.app.get('/entry/%d' % entry_id).data
        assert b'Log in to comment' in data
        assert b'name=body' not in data

    def test_logged_in_user_sees_comment_form(self):
        entry_id = self.add_entry()
        self.login()
        data = self.app.get('/entry/%d' % entry_id).data
        assert b'name=body' in data
        assert b'Log in to comment' not in data

    def test_delete_control_only_for_comment_author(self):
        entry_id = self.add_entry()
        self.login()
        self.post_comment(entry_id, 'mine')
        url = '/entry/%d' % entry_id
        assert b'class=delete-comment' in self.app.get(url).data
        self.logout()
        assert b'class=delete-comment' not in self.app.get(url).data
        flaskr.app.config['USERNAME'] = 'bob'
        try:
            self.login('bob', 'default')
            assert b'class=delete-comment' not in self.app.get(url).data
        finally:
            flaskr.app.config['USERNAME'] = 'admin'

    def test_entries_without_comments_and_many_comments_render(self):
        entry_id = self.add_entry()
        self.login()
        assert self.app.get('/entry/%d' % entry_id).status_code == 200
        for i in range(25):
            self.post_comment(entry_id, 'comment %d' % i)
        data = self.app.get('/entry/%d' % entry_id).data.decode()
        assert data.index('comment 0<') < data.index('comment 24<')
        assert self.app.get('/').status_code == 200

    def test_comments_table_exists(self):
        with flaskr.app.app_context():
            cols = [r['name'] for r in flaskr.get_db().execute(
                'PRAGMA table_info(comments)')]
        assert cols == ['id', 'entry_id', 'author', 'body', 'created_at']


if __name__ == '__main__':
    unittest.main()
