"""Browser regressions for the main flows; run with Playwright's Python package."""
import contextlib
import http.server
import json
import socketserver
import subprocess
import tempfile
import time
import threading
import unittest
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2] / 'dist'

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def log_message(self, *args):
        pass

class TestServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 64

class WorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = TestServer(('127.0.0.1', 0), QuietHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f'http://127.0.0.1:{cls.server.server_address[1]}/'
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.page = self.browser.new_page(viewport={'width': 390, 'height': 844})
        self.page.goto(self.url)
        self.page.wait_for_function("location.hash === '#encoder'")

    def tearDown(self):
        self.page.close()

    def test_component_navigation_keyboard_and_language(self):
        page = self.page
        decoder = page.locator('.nav[data-page=decoder]')
        self.assertEqual(decoder.get_attribute('data-slot'), 'button')
        decoder.focus()
        decoder.press('Space')
        self.assertTrue(page.locator('#page-decoder').is_visible())
        self.assertEqual(decoder.get_attribute('aria-current'), 'page')
        page.locator('#language').select_option('fr')
        page.wait_for_function("document.documentElement.lang === 'fr'")
        catalog = json.loads((ROOT / 'locales/fr.json').read_text())
        self.assertEqual(decoder.inner_text().strip(), catalog['Decoder'])
        page.locator('.nav[data-page=encoder]').focus()
        page.locator('.nav[data-page=encoder]').press('Enter')
        self.assertTrue(page.locator('#page-encoder').is_visible())
        page.locator('#same-mode').focus()
        page.locator('#same-mode').press('Space')
        self.assertTrue(page.locator('#same-fields').is_visible())
        self.assertTrue(page.locator('#export').is_hidden())
        page.locator('#custom-mode').focus()
        page.locator('#custom-mode').press('Enter')
        self.assertTrue(page.locator('#custom-fields').is_visible())

    def test_navigation_still_works_if_component_bundle_is_unavailable(self):
        page = self.page
        page.route('**/ui-navigation.mjs*', lambda route: route.abort())
        page.reload()
        page.wait_for_function("location.hash === '#encoder'")
        page.locator('.nav[data-page=decoder]').focus()
        page.locator('.nav[data-page=decoder]').press('Space')
        self.assertTrue(page.locator('#page-decoder').is_visible())

    def test_demo_preserves_draft_and_settings(self):
        page = self.page
        page.get_by_role('textbox', name='Message').fill('Keep this draft')
        page.locator('.transmission-settings summary').click()
        page.get_by_role('button', name='2×').click()
        page.get_by_role('button', name='Run a demo').click()
        page.locator('#result').get_by_text('Signal received. Three copies, same message. 🌊').wait_for()
        page.locator('#result').get_by_text('3 of 3 copies verified', exact=True).wait_for()
        self.assertTrue(page.locator('#result').get_by_text('3 of 3 copies verified', exact=True).is_visible())
        page.get_by_role('button', name='Encoder').click()
        self.assertEqual(page.get_by_role('textbox', name='Message').input_value(), 'Keep this draft')
        self.assertEqual(page.get_by_role('button', name='2×').get_attribute('aria-pressed'), 'true')

    def test_demo_works_after_manual_receive_speed_selection(self):
        page = self.page
        page.locator('.nav[data-page=decoder]').click()
        page.locator('.receiver-settings summary').click()
        page.locator('#rx-rate-auto').uncheck()
        page.locator('#rx-speed-preset').press('End')
        page.locator('.nav[data-page=encoder]').click()
        page.get_by_role('button', name='Run a demo').click()
        page.locator('#result').get_by_text('3 of 3 copies verified', exact=True).wait_for(timeout=15000)

    def test_tools_trainer_keyboard_touch_and_draft(self):
        page = self.page
        page.fill('#message', 'private draft')
        page.click('#personal summary')
        page.check('#remember')
        page.fill('#preset-name', 'Lab')
        page.click('#store')
        page.reload()
        page.wait_for_function("document.querySelector('#message').value === 'private draft'")
        page.click('#personal summary')
        self.assertEqual(page.inner_text('#presets code'), 'Lab')
        page.uncheck('#remember')
        page.click('.nav[data-page=tools]')
        page.click('.tool-tabs [data-tool=practice]')
        page.keyboard.press('Space')
        self.assertEqual(page.inner_text('#pattern'), '.')
        page.click('#new-letter')
        page.locator('#key').click(delay=270)
        self.assertEqual(page.inner_text('#pattern'), '-')
        page.wait_for_function("document.querySelector('#score').textContent.includes(' / 1')")
        page.check('#blind')
        self.assertEqual(page.locator('#answers button').count(),4)
        page.locator('#answers button').first.click()
        self.assertNotEqual(page.inner_text('#letter'),'?')
        page.click('.tool-tabs [data-tool=analyzer]')
        page.wait_for_function("document.querySelector('#peak').textContent.includes('Hz')")
        page.click('#snapshot')
        page.select_option('#plot','gram')
        page.click('#plus')
        self.assertIn('Δ', page.inner_text('#measure'))
        self.assertEqual(page.inner_text('#play-label'), 'Transmit')

    def test_map_comparison_and_new_modems(self):
        page = self.page
        page.click('#same-mode')
        page.click('#atlas summary')
        page.wait_for_selector('#counties path.chosen')
        self.assertIn('006037', page.inner_text('#county-code'))
        page.select_option('#county','006059')
        page.click('#add-area')
        page.wait_for_function("document.querySelector('#header-preview').textContent.includes('006059')")
        page.click('#compare-head summary')
        page.fill('#other-header',page.inner_text('#header-preview').replace('RWT','RMT'))
        self.assertIn('≠',page.inner_text('#differences'))
        self.assertIn('UTC',page.inner_text('#utc-window'))
        page.click('#custom-mode')
        page.click('.transmission-settings summary')
        page.select_option('#fec','8')
        for mode in ('ook','4fsk'):
            page.select_option('#modulation',mode)
            page.click('#loopback')
            page.locator('#result').get_by_text('Corrected bytes',exact=False).wait_for(timeout=12000)
            self.assertEqual(page.input_value('#rx-signal'),mode)
            page.click('.nav[data-page=encoder]')

    def test_chat_receives_and_requires_explicit_ack(self):
        script = """import {writeFile} from 'node:fs/promises';
import {packet,modulate,joinAudio,PROFILES,customPreambleBytes,wav} from './dist/codec.mjs';
const p=PROFILES.balanced,sr=48000;
const packetBytes=packet(new TextEncoder().encode('Incoming chat'),{kind:'text',chat:1},{id:'1111222233334444',preambleBytes:customPreambleBytes(p)});
const audio=joinAudio([new Float32Array(sr),modulate(packetBytes,p,sr),new Float32Array(sr)],sr,1);
await writeFile(process.argv[1],new Uint8Array(wav(audio,sr)));"""
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / 'chat.wav')
            subprocess.run(['node','--input-type=module','-e',script,path],cwd=str(ROOT.parent),check=True)
            browser = self.playwright.chromium.launch(args=['--use-fake-device-for-media-stream',
                '--use-fake-ui-for-media-stream','--use-file-for-fake-audio-capture='+path+'%noloop'])
            try:
                page = browser.new_page(permissions=['microphone'])
                page.goto(self.url+'#tools/chat')
                page.click('#chat [data-mic]')
                page.locator('#conversation').get_by_text('Incoming chat',exact=True).wait_for(timeout=16000)
                self.assertEqual(page.locator('#conversation .outgoing').count(),0)
                page.click('#conversation button')
                self.assertEqual(page.inner_text('#conversation .outgoing pre'),'✓')
                page.wait_for_function("document.querySelector('#conversation .outgoing small').textContent.includes('↑')",timeout=12000)
                self.assertTrue(page.is_visible('#mic-stop'))
                page.click('#mic-stop')
            finally:
                browser.close()

    def test_chat_local_session(self):
        page = self.page
        page.goto(self.url+'#tools/chat')
        page.fill('#compose','Test chat')
        page.click('#send-chat')
        page.wait_for_function("document.querySelector('#conversation small').textContent.includes('↑')",timeout=10000)
        self.assertEqual(page.inner_text('#conversation pre'),'Test chat')
        self.assertEqual(page.input_value('#compose'),'')
        self.assertFalse(page.is_visible('#mic-stop'))
        page.click('#chat-reset')
        self.assertEqual(page.inner_text('#conversation'),'')

    def test_mobile_layout_all_locales(self):
        page = self.page
        page.emulate_media(reduced_motion='reduce')
        codes = page.locator('#language option').evaluate_all('els => els.map(e => e.value)')
        for width in (320, 390):
            page.set_viewport_size({'width': width, 'height': 800})
            failures = page.evaluate("""async codes => {
                const issues = [];
                const language = document.querySelector('#language');
                function check(code, section) {
                    const width = document.documentElement.scrollWidth;
                    if (width > innerWidth + 1) {
                        const offender = [...document.querySelectorAll('main *, .mode-nav *, footer *')].find(node => {
                            const box = node.getBoundingClientRect();
                            return box.width && (box.left < -1 || box.right > innerWidth + 1);
                        });
                        issues.push([code, section, width, offender?.id || offender?.className]);
                    }
                }
                const press = selector => {
                    const node = document.querySelector(selector);
                    if (node.dataset.slot === 'button') node.dispatchEvent(new Event('signal-lab-press'));
                    else node.click();
                };
                for (const code of codes) {
                    await new Promise(resolve => {
                        window.addEventListener('signal-lab-locale-change', resolve, {once:true});
                        language.value = code;
                        language.dispatchEvent(new Event('change'));
                    });
                    press('.nav[data-page=encoder]');
                    for (const mode of ['custom','same','morse']) {
                        press('#'+mode+'-mode');
                        check(code, mode);
                    }
                    press('.nav[data-page=decoder]');
                    check(code, 'decoder');
                    for (const topic of document.querySelectorAll('.lesson-tabs button')) {
                        topic.click();
                        check(code, topic.dataset.lesson);
                    }
                    press('#try-channel')
                    check(code, 'channel')
                    press('.nav[data-page=history]');
                    check(code, 'log');
                    press('.nav[data-page=tools]');
                    for(const link of document.querySelectorAll('.tool-tabs button')){
                        link.click();
                        check(code,link.dataset.tool);
                    }
                }
                return issues;
            }""", codes)
            self.assertFalse(failures, (width, failures[:20]))

    def test_receiver_setup_and_monitor(self):
        page = self.page
        page.click('#signal-high')
        page.click('.share-settings summary')
        page.click('#prepare-receiver')
        self.assertEqual(page.input_value('#rx-signal'), 'dbpsk:20500')
        self.assertTrue(page.is_checked('#rx-rate-auto'))
        page.click('#mobile-monitor summary')
        self.assertIn('20.5', page.inner_text('#scope-frequency'))
        page.select_option('#rx-signal', 'bfsk')
        self.assertIn('1.2', page.inner_text('#scope-frequency'))
        page.set_viewport_size({'width': 1200, 'height': 800})
        page.wait_for_selector('.instrument-rail #scope')

    def test_search_and_lesson_shortcuts(self):
        page = self.page
        page.click('.nav[data-page=learn]')
        page.click('#try-channel')
        self.assertTrue(page.locator('#channel h2').evaluate('el => document.activeElement === el'))
        page.fill('#search', 'Avalanche Watch')
        page.press('#search', 'Enter')
        page.wait_for_selector('.event-reference[open]')
        page.fill('#event-filter', 'Avalanche Watch')
        self.assertEqual(page.locator('.event-reference-entry:visible').count(), 1)
        page.fill('#event-filter', 'zzzunknown')
        self.assertEqual(page.inner_text('#event-count'), 'No results')
        page.fill('#event-filter', '')
        self.assertEqual(page.locator('.event-reference-entry:visible').count(), 57)

    def test_mobile_actions_and_result_remain_reachable(self):
        page = self.page
        self.assertEqual(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), True)
        actions = page.locator('#transmit-actions')
        self.assertEqual(actions.evaluate('(element) => getComputedStyle(element).position'), 'static')
        initial_top = actions.bounding_box()['y']
        self.assertLessEqual(page.locator('#play').bounding_box()['y'] + page.locator('#play').bounding_box()['height'], 844)
        actions.evaluate("el => el.scrollIntoView({block:'center'})")
        for selector in ('#play', '#export', '#loopback'):
            box = page.locator(selector).bounding_box()
            self.assertIsNotNone(box)
            self.assertGreaterEqual(box['width'], 44)
            self.assertGreaterEqual(box['height'], 44)
            self.assertGreaterEqual(box['y'], 0)
            self.assertLessEqual(box['y'] + box['height'], 844)
        page.evaluate('window.scrollTo(0, 0)')
        self.assertAlmostEqual(actions.bounding_box()['y'], initial_top, delta=1)
        page.get_by_role('button', name='Test in decoder').click()
        page.locator('#result').get_by_text('Hello from the other side of the room. 🌊').wait_for()
        self.assertTrue(page.locator('#result').is_visible())

    def test_settings_and_accessible_learning_state(self):
        page = self.page
        page.locator('.nav[data-page=decoder]').click()
        page.get_by_role('button', name='Match the sender’s speed').click()
        self.assertTrue(page.locator('.receiver-settings').get_attribute('open') is not None)
        self.assertTrue(page.locator('#morse-rx-wpm').evaluate('(el) => document.activeElement === el'))
        page.get_by_role('button', name='Learn', exact=True).click()
        page.get_by_role('button', name='Morse code', exact=True).click()
        self.assertEqual(page.get_by_role('button', name='Morse code', exact=True).get_attribute('aria-pressed'), 'true')
        self.assertEqual(page.get_by_role('button', name='Sound & bits', exact=True).get_attribute('aria-pressed'), 'false')

    def test_theme_toggle_follows_system_then_persists_and_localizes(self):
        page = self.page
        page.emulate_media(color_scheme='light')
        page.reload()
        page.wait_for_function("document.documentElement.dataset.theme === 'light'")
        self.assertEqual(page.locator('#theme-icon').get_attribute('href'), '#moon-icon')
        self.assertEqual(page.locator('#theme').get_attribute('aria-label'), 'Switch to dark mode')
        page.emulate_media(color_scheme='dark')
        page.wait_for_function("document.documentElement.dataset.theme === 'dark'")
        self.assertEqual(page.locator('#theme-icon').get_attribute('href'), '#sun-icon')
        page.locator('#theme').click()
        self.assertEqual(page.locator('html').get_attribute('data-theme'), 'light')
        page.reload()
        self.assertEqual(page.locator('html').get_attribute('data-theme'), 'light')
        page.locator('#language').select_option('fr')
        page.wait_for_function("document.documentElement.lang === 'fr'")
        catalog = json.loads((ROOT / 'locales/fr.json').read_text(encoding='utf-8'))
        self.assertEqual(page.locator('#theme').get_attribute('aria-label'), catalog['Switch to dark mode'])
        page.locator('#theme').click()
        self.assertEqual(page.locator('html').get_attribute('data-theme'), 'dark')
        self.assertEqual(page.locator('#theme').get_attribute('aria-label'), catalog['Switch to light mode'])

    def test_locales_cover_live_ui_policy_pages_persistence_and_rtl(self):
        page = self.page
        french = json.loads((ROOT / 'locales/fr.json').read_text(encoding='utf-8'))
        arabic = json.loads((ROOT / 'locales/ar.json').read_text(encoding='utf-8'))
        self.assertEqual(page.locator('#language option').count(), 30)
        self.assertEqual(page.locator('#language option').evaluate_all('(nodes) => nodes.some(node => node.disabled)'), False)
        locale_codes = page.locator('#language option').evaluate_all('(nodes) => nodes.map(node => node.value)')
        for locale in locale_codes:
            catalog = json.loads((ROOT / f'locales/{locale}.json').read_text(encoding='utf-8'))
            page.locator('#language').select_option(locale)
            page.wait_for_function('(code) => document.documentElement.lang === code', arg=locale)
            self.assertEqual(page.locator('#page-encoder h1').inner_text(), catalog['Encoder'], locale)
        page.locator('#language').select_option('fr')
        page.wait_for_function("document.documentElement.lang === 'fr'")
        self.assertEqual(page.locator('html').get_attribute('lang'), 'fr')
        page.get_by_role('heading', name=french['Encoder'], level=1).wait_for()
        speed_label = french['{profile} · {baud} bit/s'].format(profile=french['Balanced'], baud='300')
        self.assertEqual(page.locator('#speed-preset-value').inner_text(), speed_label)
        page.locator('.transmission-settings summary').click()
        page.get_by_role('button', name='2×').click()
        copy_summary = french['{modulation}{carrier} · {profile} · {total} {copyWord}'].format(
            modulation='BFSK', carrier='', profile=french['Balanced'], total='2', copyWord=french['copies'])
        self.assertEqual(page.locator('.transmission-settings summary span').inner_text(), copy_summary)
        page.reload()
        page.wait_for_function("document.documentElement.lang === 'fr'")
        self.assertEqual(page.locator('html').get_attribute('lang'), 'fr')
        page.goto(self.url + 'privacy.html')
        page.wait_for_function("document.documentElement.lang === 'fr'")
        self.assertEqual(page.locator('html').get_attribute('lang'), 'fr')
        page.get_by_role('heading', name=french['Privacy notice'], level=1).wait_for()
        page.locator('#language').select_option('ar')
        page.wait_for_function("document.documentElement.lang === 'ar' && document.documentElement.dir === 'rtl'")
        self.assertEqual(page.locator('html').get_attribute('lang'), 'ar')
        self.assertEqual(page.locator('html').get_attribute('dir'), 'rtl')
        page.get_by_role('heading', name=arabic['Privacy notice'], level=1).wait_for()

    def test_locale_detection_and_latest_selection_wins(self):
        for requested, expected in [('zh-Hant-TW', 'zh-Hant'), ('zh-Hans-CN', 'zh-Hans'), ('zh', 'zh-Hans'), ('pt-BR-u-nu-latn', 'pt-BR'), ('fr-CA', 'fr')]:
            context = self.browser.new_context(locale=requested)
            try:
                page = context.new_page()
                page.goto(self.url)
                page.wait_for_function('(code) => document.documentElement.lang === code', arg=expected)
            finally:
                context.close()
        page = self.page
        page.route('**/locales/fr.json*', lambda route: (time.sleep(.5), route.continue_()))
        page.evaluate("""() => {
            const select = document.querySelector('#language');
            select.value = 'fr'; select.dispatchEvent(new Event('change'));
            select.value = 'en'; select.dispatchEvent(new Event('change'));
        }""")
        page.wait_for_timeout(800)
        self.assertEqual(page.locator('html').get_attribute('lang'), 'en')
        self.assertEqual(page.locator('#language').input_value(), 'en')

    def test_localized_mobile_layout_controls_and_plural(self):
        page = self.page
        for width in (320, 390):
            page.set_viewport_size({'width': width, 'height': 844})
            for locale in ('en', 'de', 'el', 'uk', 'ar', 'he', 'cs'):
                page.locator('#language').select_option(locale)
                page.wait_for_function('(code) => document.documentElement.lang === code', arg=locale)
                self.assertEqual(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), True, (width, locale))
                for control in ('#language', '#theme'):
                    self.assertGreaterEqual(page.locator(control).bounding_box()['height'], 44)
        page.locator('#language').select_option('cs')
        page.wait_for_function("document.documentElement.lang === 'cs'")
        page.locator('.transmission-settings summary').click()
        for count in (2, 3):
            page.locator(f'[data-repeat="{count}"]').click()
            self.assertIn(f'{count} kopie', page.locator('.transmission-settings summary span').inner_text())
        page.locator('#language').select_option('ar')
        page.wait_for_function("document.documentElement.lang === 'ar'")
        page.locator('[data-repeat="2"]').click()
        self.assertIn('نسختين', page.locator('.transmission-settings summary span').inner_text())

    def test_event_catalog_and_location_reference(self):
        page = self.page
        page.locator('#same-mode').click()
        self.assertGreaterEqual(page.locator('#event option').count(), 50)
        page.locator('#event').select_option('AVA')
        page.wait_for_timeout(200)
        self.assertIn('-AVA-', page.locator('#header-preview').inner_text())
        page.locator('#location-reference summary').click()
        page.locator('#location-reference-state').select_option('TX')
        row = page.locator('#location-reference-list button').filter(has_text='Travis')
        self.assertIn('048453', row.inner_text())
        row.click()
        self.assertIn('048453', page.locator('#locations').input_value())
        page.locator('#location-reference-partition').select_option('2')
        self.assertIn('248453', row.inner_text())
        row.click()
        self.assertIn('248453', page.locator('#locations').input_value())
        page.locator('#loopback').click()
        page.locator('#result').get_by_text('Avalanche Watch').wait_for(timeout=15000)
        self.assertIn('AVA', page.locator('#result').inner_text())
        page.locator('.nav[data-page=learn]').click()
        page.locator('.lesson-tabs [data-lesson=same]').click()
        page.locator('.event-reference summary').click()
        self.assertEqual(page.locator('#event-reference-list .event-reference-entry').count(), 57)
        self.assertTrue(page.locator('#event-reference-list').get_by_text('AVA', exact=True).is_visible())
        self.assertEqual(page.locator('#event-reference-list').get_attribute('lang'), 'en')

    def test_spanish_event_reference_and_results(self):
        page = self.page
        page.locator('#language').select_option('es')
        page.wait_for_function("document.documentElement.lang === 'es'")
        page.locator('#same-mode').click()
        self.assertEqual(page.locator('#event option').count(), 57)
        page.locator('#event').select_option('AVA')
        self.assertIn('Vigilancia de avalancha', page.locator('#event option:checked').inner_text())
        self.assertEqual(page.locator('#event option:checked').get_attribute('lang'), 'es')
        page.locator('#loopback').click()
        page.locator('#result').get_by_text('Vigilancia de avalancha').wait_for(timeout=15000)
        page.locator('.nav[data-page=learn]').click()
        page.locator('.lesson-tabs [data-lesson=same]').click()
        page.locator('.event-reference summary').click()
        self.assertEqual(page.locator('#event-reference-list').get_attribute('lang'), 'es')
        self.assertEqual(page.locator('#event-reference-list .event-reference-entry').count(), 57)
        self.assertTrue(page.locator('#event-reference-list').get_by_text('Vigilancia de avalancha', exact=False).is_visible())
        self.assertIn('inciertos', page.locator('#event-reference-list').inner_text())
        page.locator('#language').select_option('fr')
        page.wait_for_function("document.documentElement.lang === 'fr'")
        self.assertEqual(page.locator('#event-reference-list').get_attribute('lang'), 'fr')
        self.assertIn('Veille d’avalanche', page.locator('#event-reference-list').inner_text())
        self.assertEqual(page.locator('#event').input_value(), 'AVA')
        page.locator('.nav[data-page=decoder]').click()
        self.assertIn('Veille d’avalanche', page.locator('#result').inner_text())
        page.locator('.nav[data-page=learn]').click()
        for code, expected in [('de', 'Lawinen-Vorwarnung'), ('it', 'Vigilanza per valanghe'), ('pt-BR', 'Vigilância de avalanche'), ('pt-PT', 'Vigilância de avalanche'), ('es', 'Vigilancia de avalancha')]:
            page.locator('#language').select_option(code)
            page.wait_for_function('(locale) => document.documentElement.lang === locale', arg=code)
            self.assertEqual(page.locator('#event-reference-list').get_attribute('lang'), code)
            self.assertIn(expected, page.locator('#event-reference-list').inner_text())
            self.assertEqual(page.locator('#event').input_value(), 'AVA')
        page.route('**/event-locales/ko.mjs*', lambda route: route.abort())
        page.locator('#language').select_option('ko')
        page.wait_for_function("document.documentElement.lang === 'ko'")
        self.assertEqual(page.locator('#event-reference-list').get_attribute('lang'), 'en')
        self.assertIn('Avalanche Watch', page.locator('#event-reference-list').inner_text())
        self.assertTrue(page.locator('#lesson-same .event-english-note').first.is_visible())
        self.assertEqual(page.locator('#event').input_value(), 'AVA')

    def test_all_event_languages_and_bidirectional_layout(self):
        page = self.page
        page.set_viewport_size({'width': 390, 'height': 844})
        page.locator('#same-mode').click()
        page.locator('#event').select_option('AVA')
        page.locator('.nav[data-page=learn]').click()
        page.locator('.lesson-tabs [data-lesson=same]').click()
        page.locator('.event-reference summary').click()
        for locale in page.locator('#language option').evaluate_all('(nodes) => nodes.map(node => node.value)'):
            page.locator('#language').select_option(locale)
            page.wait_for_function('(code) => document.documentElement.lang === code', arg=locale)
            self.assertEqual(page.locator('#event-reference-list').get_attribute('lang'), locale)
            self.assertEqual(page.locator('#event-reference-list .event-reference-entry').count(), 57)
            self.assertEqual(page.locator('#event').input_value(), 'AVA')
            self.assertEqual(page.locator('#event option:checked').get_attribute('lang'), locale)
            if locale != 'en':
                reference = page.evaluate('''async (code) => {
                    const pack = await import(`./event-locales/${code}.mjs?v=0.1.0`);
                    const entry = [...document.querySelectorAll('#event-reference-list .event-reference-entry')]
                        .find(node => node.querySelector('code').textContent === 'AVA');
                    return {name: pack.names.AVA, explanation: pack.watch,
                            shownName: entry.querySelector('dt').textContent,
                            shownExplanation: entry.querySelector('dd').textContent};
                }''', locale)
                self.assertIn(reference['name'], page.locator('#event option:checked').inner_text())
                self.assertIn(reference['name'], reference['shownName'])
                self.assertEqual(reference['explanation'], reference['shownExplanation'])
                self.assertFalse(page.locator('#lesson-same .event-english-note').first.is_visible())
            for width in (320, 390):
                page.set_viewport_size({'width': width, 'height': 844})
                self.assertEqual(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), True, (locale, width))
            if locale in ('ar', 'he'):
                self.assertEqual(page.locator('html').get_attribute('dir'), 'rtl')

    def test_encoder_names_exact_receiver_signal(self):
        page = self.page
        choices = [('bfsk', '1800', 'bfsk'), ('dbpsk', '1800', 'dbpsk:1800'),
                   ('dbpsk', '20500', 'dbpsk:20500'), ('dqpsk', '1800', 'dqpsk:1800'),
                   ('dqpsk', '20500', 'dqpsk:20500')]
        page.locator('.transmission-settings summary').click()
        for locale in ('en', 'fr', 'ar'):
            page.locator('#language').select_option(locale)
            page.wait_for_function('(code) => document.documentElement.lang === code', arg=locale)
            for modulation, carrier, value in choices:
                page.locator('#modulation').select_option(modulation)
                if modulation != 'bfsk':
                    page.locator('#carrier').select_option(carrier)
                page.wait_for_function("([value]) => document.querySelector('#receiver-choice').textContent === document.querySelector(`#rx-signal option[value=\"${value}\"]`).textContent", arg=[value])
                self.assertTrue(page.locator('.receiver-choice-help').is_visible())
                self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'))

    def test_phase_modes_round_trip_and_receiver_matches(self):
        page = self.page
        for mode in ('dbpsk', 'dqpsk'):
            if page.locator('.transmission-settings').get_attribute('open') is None:
                page.locator('.transmission-settings summary').click()
            page.locator('#modulation').select_option(mode)
            page.get_by_role('button', name='Test in decoder').click()
            page.locator('#result').get_by_text('Hello from the other side of the room. 🌊').wait_for(timeout=15000)
            self.assertIn(mode.upper(), page.locator('#result').inner_text())
            self.assertEqual(page.locator('#rx-signal').input_value(), f'{mode}:1800')
            page.get_by_role('button', name='Encoder').click()
        page.get_by_role('button', name='Learn', exact=True).click()
        self.assertTrue(page.get_by_role('table', name='Custom data modulation at a glance').is_visible())
        self.assertEqual(page.evaluate('document.documentElement.scrollWidth <= innerWidth'), True)

    def test_high_frequency_phase_round_trip_and_device_research(self):
        page = self.page
        page.locator('#signal-high').click()
        self.assertEqual(page.locator('#signal-high').get_attribute('aria-pressed'), 'true')
        self.assertIn('DBPSK · 20.5 kHz', page.locator('.transmission-settings summary').inner_text())
        page.get_by_role('button', name='Test in decoder').click()
        page.locator('#result').get_by_text('Hello from the other side of the room. 🌊').wait_for(timeout=15000)
        self.assertIn('20.5 kHz', page.locator('#result').inner_text())
        self.assertEqual(page.locator('#rx-signal').input_value(), 'dbpsk:20500')
        page.get_by_role('button', name='Encoder').click()
        page.locator('#open-device-guide').click()
        self.assertTrue(page.locator('#device-research').get_attribute('open') is not None)
        self.assertTrue(page.get_by_text('Other models and newer generations may work', exact=False).is_visible())
        self.assertTrue(page.get_by_role('link', name='Apple iPhone 16 Pro Max').is_visible())

    def test_speed_presets_and_shared_receiver_settings(self):
        page = self.page
        slider = page.locator('#speed-preset')
        slider.press('Home')
        self.assertIn('Resilient', slider.get_attribute('aria-valuetext'))
        page.locator('#signal-high').click()
        page.locator('.share-settings summary').click()
        link = page.locator('#share-link').input_value()
        self.assertNotIn('Hello', link)
        page.goto(link)
        self.assertEqual(page.locator('#rx-signal').input_value(), 'dbpsk:20500')
        self.assertTrue(page.locator('#rx-rate-auto').is_checked())
        self.assertIn('detects speed automatically', page.locator('#shared-settings-note').inner_text())
        self.assertEqual(page.locator('#listen-label').inner_text(), 'Start microphone')
        page.locator('.receiver-settings summary').click()
        self.assertTrue(page.locator('#rx-speed-preset').is_disabled())
        page.locator('#rx-rate-auto').uncheck()
        self.assertTrue(page.locator('#rx-speed-preset').is_enabled())
        self.assertIn('Manual speed is on', page.locator('#rx-signal-help').inner_text())
        self.assertFalse(page.locator('#shared-settings-note').is_visible())

    def test_interactive_comparison_updates(self):
        page = self.page
        page.get_by_role('button', name='Learn', exact=True).click()
        page.locator('#experiment-mode').select_option('dqpsk')
        page.locator('#experiment-carrier').select_option('20500')
        self.assertIn('DQPSK', page.locator('#experiment-status').inner_text())
        self.assertTrue(page.locator('#experiment-spectrum').is_visible())
        page.locator('#experiment-bits').fill('010')
        self.assertIn('eight', page.locator('#experiment-status').inner_text())

    def test_lab_tools_on_narrow_screens(self):
        page = self.page
        page.set_viewport_size({'width': 320, 'height': 690})
        page.click('.nav[data-page=learn]')
        page.click('#try-channel')
        page.wait_for_function("document.querySelector('#decoded').textContent === 'SL'")
        page.fill('#sim-text', '你好')
        page.wait_for_function("document.querySelector('#decoded').textContent === '你好'")
        page.locator('#sim-gain').press('Home')
        page.wait_for_function("document.querySelector('#sim-result').textContent === 'Not detected'")
        page.select_option('#language', 'ar')
        page.wait_for_function("document.documentElement.dir === 'rtl'")
        self.assertLessEqual(page.evaluate('document.body.scrollWidth'), 320)
        page.click('.nav[data-page=encoder]')
        page.click('#same-mode')
        page.click('#study summary')
        page.fill('#locations', '106037')
        page.wait_for_function("document.querySelectorAll('#areas .marked').length === 1")
        page.click('#sequence button:last-child')
        self.assertTrue(page.inner_text('#study-detail'))
        page.fill('#sender', 'bad')
        page.wait_for_selector('#sender[aria-invalid=true]')
        self.assertTrue(page.locator('#study').is_hidden())
        self.assertLessEqual(page.evaluate('document.body.scrollWidth'), 320)

    def test_settings_qr_monitor_and_offline_receiver(self):
        page = self.page
        page.fill('#message', 'private draft')
        page.click('.share-settings summary')
        page.click('#signal-high')
        page.wait_for_function("document.querySelector('#qr').dataset.url?.includes('20500')")
        url = page.input_value('#share-link')
        self.assertNotIn('private', url)
        page.click('#probe')
        page.wait_for_function("document.querySelector('#probe').textContent === 'Stop'")
        page.click('#probe')
        self.assertEqual(page.input_value('#message'), 'private draft')
        page.click('#mobile-monitor summary')
        page.select_option('#view', 'history')
        page.click('#freeze')
        self.assertEqual(page.get_attribute('#freeze', 'aria-pressed'), 'true')
        page.click('#freeze')
        page.select_option('#view', 'fft')
        page.click('#offline')
        page.wait_for_function("navigator.serviceWorker.controller !== null")
        page.context.set_offline(True)
        page.goto(url)
        page.wait_for_selector('#shared-settings-note')
        self.assertEqual(page.input_value('#rx-signal'), 'dbpsk:20500')
        page.select_option('#language', 'fr')
        page.wait_for_function("document.documentElement.lang === 'fr'")
        page.click('.nav[data-page=learn]')
        page.click('#try-channel')
        page.wait_for_function("document.querySelector('#decoded').textContent === 'SL'")

    def test_long_pcm_wav_import(self):
        page = self.page
        script = """import {open} from 'node:fs/promises';
import {createCustomStream,wavHeader,pcm16} from './dist/custom-stream.mjs';
import {PROFILES} from './dist/codec.mjs';
const s=createCustomStream(new Uint8Array(3800).fill(65),{kind:'text'},PROFILES.resilient,1,'1234567890abcdef',12000);
const f=await open(process.argv[1],'w');await f.write(wavHeader(s.length,s.sr));
while(!s.done)await f.write(pcm16(s.read(24000)));await f.close();"""
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / 'long.wav')
            subprocess.run(['node', '--input-type=module', '-e', script, path], cwd=str(ROOT.parent), check=True)
            page.locator('.nav[data-page=decoder]').click()
            page.locator('#audio-file').set_input_files(path)
            page.locator('#result').get_by_text('1 of 1 copies verified', exact=True).wait_for(timeout=60000)
            self.assertIn('3.7 KiB', page.locator('#result').inner_text())
            self.assertTrue(page.locator('#result-source').inner_text().startswith('Imported WAV'))

    def test_large_transfer_has_no_five_minute_cap(self):
        page = self.page
        page.get_by_role('textbox', name='Message').fill('x' * 8192)
        page.locator('.transmission-settings summary').click()
        page.get_by_label('Modem profile').select_option('resilient')
        page.wait_for_timeout(300)
        self.assertNotEqual(page.locator('#duration-estimate').inner_text(), 'Over 5 minutes')
        self.assertFalse(page.locator('#signal-limit').is_visible())

    def test_entry_starts_at_top_and_deep_links_work(self):
        page = self.page
        for fragment, heading in [('', 'Encoder'), ('#encoder', 'Encoder'), ('#decoder', 'Decoder'), ('#learn/morse', 'Signal notes')]:
            page.goto('about:blank')
            page.goto(self.url + fragment)
            page.get_by_role('heading', name=heading, level=1).wait_for()
            self.assertAlmostEqual(page.evaluate('window.scrollY'), 0, delta=1, msg=fragment or 'root')
            self.assertTrue(page.locator('.mode-nav').is_visible())
        self.assertEqual(page.get_by_role('button', name='Morse code', exact=True).get_attribute('aria-pressed'), 'true')
        page.locator('.brand').click()
        self.assertTrue(page.get_by_role('heading', name='Encoder', level=1).is_visible())
        self.assertAlmostEqual(page.evaluate('window.scrollY'), 0, delta=1)

    def test_header_stays_visible_when_scrolling(self):
        page = self.page
        page.get_by_role('button', name='Learn', exact=True).click()
        page.mouse.wheel(0, 1400)
        page.wait_for_timeout(150)
        self.assertAlmostEqual(page.locator('.appbar').evaluate('(el) => el.getBoundingClientRect().top'), 0, delta=1)
        self.assertEqual(page.locator('.appbar .repo-link').count(), 0)

    def test_custom_stream_playback_completes(self):
        page = self.page
        page.get_by_role('textbox', name='Message').fill('Hi')
        page.locator('#play').click()
        page.wait_for_function("document.querySelector('#play-label').textContent === 'Stop'")
        page.wait_for_selector('#transmit-actions + #playback-timeline progress')
        page.wait_for_function("document.querySelector('#play-label').textContent === 'Transmit'", timeout=15000)

    def test_live_microphone_keeps_earlier_messages_visible(self):
        script = """import {writeFile} from 'node:fs/promises';
import {packet,modulate,joinAudio,PROFILES,customPreambleBytes,wav} from './dist/codec.mjs';
const p=PROFILES.balanced, sr=48000, meta={kind:'text'}, enc=new TextEncoder();
const signals=['First message','Second message'].map((text,index)=>modulate(packet(enc.encode(text),meta,{id:index?'2222222222222222':'1111111111111111',preambleBytes:customPreambleBytes(p)}),p,sr));
const audio=joinAudio([new Float32Array(sr),...signals,new Float32Array(sr)],sr,1);
await writeFile(process.argv[1],new Uint8Array(wav(audio,sr)));"""
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / 'microphone.wav')
            subprocess.run(['node', '--input-type=module', '-e', script, path], cwd=str(ROOT.parent), check=True)
            browser = self.playwright.chromium.launch(args=[
                '--use-fake-device-for-media-stream',
                '--use-fake-ui-for-media-stream',
                '--use-file-for-fake-audio-capture=' + path + '%noloop',
            ])
            try:
                context = browser.new_context(permissions=['microphone'], viewport={'width': 390, 'height': 844})
                page = context.new_page()
                page.goto(self.url)
                page.wait_for_function("location.hash === '#encoder'")
                page.locator('.nav[data-page=decoder]').click()
                page.locator('#listen').click()
                page.locator('#result').get_by_text('First message', exact=True).wait_for(timeout=20000)
                page.locator('#result').get_by_text('Second message', exact=True).wait_for(timeout=20000)
                previous = page.locator('#earlier-receptions')
                self.assertTrue(previous.get_by_text('First message', exact=True).is_visible())
                self.assertTrue(page.locator('#result').get_by_text('Second message', exact=True).is_visible())
                self.assertEqual(page.locator('#count').inner_text(), '2')
                page.click('.nav[data-page=learn]')
                page.click('#mic-stop')
                self.assertTrue(page.locator('#mic-stop').is_hidden())
                page.click('.nav[data-page=decoder]')
                self.assertTrue(previous.get_by_text('First message', exact=True).is_visible())
                previous.get_by_role('button', name='Open log').click()
                self.assertTrue(page.locator('#history-list').get_by_text('First message', exact=True).is_visible())
                self.assertTrue(page.locator('#history-list').get_by_text('Second message', exact=True).is_visible())
                context.close()
            finally:
                browser.close()

    def test_same_study_context(self):
        page = self.page
        page.get_by_role('button', name='EAS / SAME', exact=True).click()
        self.assertTrue(page.get_by_text('EAS tones are regulated').is_visible())
        self.assertTrue(page.get_by_text('In the U.S., FCC rules restrict transmitting EAS codes', exact=False).is_visible())

    def test_same_study_is_silent_and_cannot_export(self):
        page = self.page
        page.get_by_role('button', name='EAS / SAME', exact=True).click()
        self.assertFalse(page.locator('#export').is_visible())
        self.assertTrue(page.get_by_text('Prefer the silent decoder test.', exact=False).is_visible())
        self.assertEqual(page.locator('#loopback').get_attribute('class').split().count('primary'), 1)
        # The handler must refuse export even if invoked outside the visible UI.
        page.locator('#export').evaluate('(element) => element.click()')
        page.get_by_text('EAS WAV export is unavailable.', exact=False).last.wait_for()
        page.get_by_role('button', name='Test in decoder').click()
        page.locator('#result').get_by_text('3 matching SAME headers', exact=True).wait_for(timeout=15000)
        self.assertFalse(page.locator('#playback-timeline').is_visible())
        page.get_by_role('button', name='Encoder').click()
        page.get_by_role('button', name='Morse', exact=True).click()
        self.assertTrue(page.locator('#export').is_visible())
        page.get_by_role('button', name='Custom data', exact=True).click()
        self.assertTrue(page.locator('#export').is_visible())

    def test_eas_playback_confirmation_and_escape(self):
        page = self.page
        page.get_by_role('button', name='EAS / SAME', exact=True).click()
        page.evaluate("""() => {
            window.__testAudioStarts = 0;
            AudioContext.prototype.createBufferSource = function() {
                return { connect() {}, disconnect() {}, start() {
                    window.__testAudioStarts++;
                    queueMicrotask(() => this.onended && this.onended());
                }};
            };
        }""")
        page.locator('#play').click()
        dialog = page.get_by_role('alertdialog', name='Before playing EAS tones')
        dialog.wait_for()
        self.assertTrue(page.locator('#eas-play-cancel').evaluate('(el) => document.activeElement === el'))
        self.assertEqual(page.evaluate('window.__testAudioStarts'), 0)
        page.keyboard.press('Escape')
        self.assertFalse(dialog.is_visible())
        self.assertEqual(page.evaluate('window.__testAudioStarts'), 0)
        page.locator('#play').click()
        dialog.wait_for()
        page.locator('#eas-play-cancel').click()
        self.assertFalse(dialog.is_visible())
        self.assertEqual(page.evaluate('window.__testAudioStarts'), 0)
        page.locator('#play').click()
        dialog.wait_for()
        page.locator('#eas-play-confirm').click()
        page.wait_for_function('window.__testAudioStarts === 1')
        self.assertFalse(dialog.is_visible())
        self.assertEqual(page.evaluate('window.__testAudioStarts'), 1)

    def test_eas_dialogs_are_centered_and_usable_at_different_sizes(self):
        page = self.page
        for width, height, language in [(1440, 900, 'en'), (390, 844, 'ar'), (320, 360, 'en')]:
            with self.subTest(width=width, height=height, language=language):
                page.set_viewport_size({'width': width, 'height': height})
                page.locator('#language').select_option(language)
                page.locator('#same-mode').click()
                page.locator('#play').focus()
                page.locator('#play').click()
                for selector, trigger in [
                    ('#eas-play-dialog', '#play'),
                    ('#eas-attention-dialog', '#attention'),
                ]:
                    if selector == '#eas-attention-dialog':
                        page.locator('#attention').evaluate("el => { el.closest('details').open = true; }")
                        page.locator(trigger).focus()
                        page.locator(trigger).click()
                    dialog = page.locator(selector)
                    dialog.wait_for(state='visible')
                    box = dialog.bounding_box()
                    self.assertAlmostEqual(box['x'] + box['width'] / 2, width / 2, delta=1)
                    self.assertAlmostEqual(box['y'] + box['height'] / 2, height / 2, delta=1)
                    self.assertGreaterEqual(box['x'], 15)
                    self.assertGreaterEqual(box['y'], 15)
                    self.assertLessEqual(box['x'] + box['width'], width - 15)
                    self.assertLessEqual(box['y'] + box['height'], height - 15)
                    self.assertEqual(dialog.evaluate('(el) => el.scrollWidth <= el.clientWidth'), True)
                    for button in dialog.locator('button').all():
                        button.scroll_into_view_if_needed()
                        self.assertGreaterEqual(button.bounding_box()['height'], 44)
                        self.assertEqual(button.evaluate('(el) => el.scrollWidth <= el.clientWidth'), True)
                    page.keyboard.press('Escape')
                    self.assertFalse(dialog.is_visible())
                    page.wait_for_function('(selector) => document.activeElement === document.querySelector(selector)', arg=trigger)

    def test_attention_signal_confirmation_is_silent(self):
        page = self.page
        page.get_by_role('button', name='EAS / SAME', exact=True).click()
        page.get_by_text('Announcement & attention signal').click()
        checkbox = page.locator('#attention')
        checkbox.click()
        dialog = page.get_by_role('alertdialog', name='Include the attention signal?')
        dialog.wait_for()
        self.assertFalse(checkbox.is_checked())
        self.assertTrue(page.locator('#eas-attention-cancel').evaluate('(el) => document.activeElement === el'))
        page.keyboard.press('Escape')
        self.assertFalse(dialog.is_visible())
        self.assertFalse(checkbox.is_checked())
        checkbox.click()
        dialog.wait_for()
        page.locator('#eas-attention-cancel').click()
        self.assertFalse(checkbox.is_checked())
        checkbox.click()
        dialog.wait_for()
        page.locator('#eas-attention-confirm').click()
        self.assertTrue(checkbox.is_checked())
        self.assertFalse(page.locator('#playback-timeline').is_visible())
        page.locator('#play').click()
        playback = page.get_by_role('alertdialog', name='Before playing EAS tones')
        playback.wait_for()
        self.assertTrue(page.locator('#eas-dialog-attention').is_visible())
        self.assertIn('eas-dialog-attention', playback.get_attribute('aria-describedby'))
        page.keyboard.press('Escape')
        checkbox.click()
        self.assertFalse(checkbox.is_checked())
        page.locator('#play').click()
        playback.wait_for()
        self.assertFalse(page.locator('#eas-dialog-attention').is_visible())
        self.assertNotIn('eas-dialog-attention', playback.get_attribute('aria-describedby'))
        page.keyboard.press('Escape')

if __name__ == '__main__':
    unittest.main()
