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

    def test_comments_table_exists(self):
        with flaskr.app.app_context():
            cols = [r['name'] for r in flaskr.get_db().execute(
                'PRAGMA table_info(comments)')]
        assert cols == ['id', 'entry_id', 'author', 'body', 'created_at']

    def test_login_records_username_in_session(self):
        self.login()
        with self.app.session_transaction() as sess:
            assert sess['username'] == 'admin'
        self.logout()
        with self.app.session_transaction() as sess:
            assert 'username' not in sess


if __name__ == '__main__':
    unittest.main()
