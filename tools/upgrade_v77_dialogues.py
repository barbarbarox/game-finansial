#!/usr/bin/env python3
"""
Life Journey v7.7 — Rewrite all 12 NPC dialogue files and 4 Story Chapters
with lively, natural, slang/gaul Indonesian voices unique to each character,
zero robotic phrasing, zero emoji clutter in buttons, and 100% preserved effects/triggers.
"""
import json
from pathlib import Path

BASE = Path("/home/abarox/Desktop/prototipe web statis game/game/data")
DLG = BASE / "dialogues"
STORY = BASE / "stories"


def write_json(path: Path, data: dict):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Updated {path.relative_to(BASE)}")


DIALOGUES = {
    "dia_budi_school.json": {
        "id": "dia_budi_school",
        "npcId": "npc_budi",
        "npcName": "Budi",
        "portrait": "assets/portraits/portrait_teman_l.png",
        "timeGreetings": {
            "pagi": "Woy pagi {player}! Tumben nggak telat, haha!",
            "siang": "Yoo {player}! Jam istirahat nih, perut udah demo!",
            "sore": "Eh {player}! Akhirnya kelar juga kelas, mau nongkrong?",
            "malam": "Buset, malam-malam masih berkeliaran aja lu, {player}!"
        },
        "variedChats": [
            {
                "text": "Eh seriusan deh, mabar di Pixel Arena bareng tuh bukan buang waktu doang — Kerja Tim, Komunikasi, sama Kecerdasan langsung naik barengan lho!",
                "expression": "surprised",
                "playerExpression": "surprised"
            },
            {
                "text": "Kemarin aku nyoba nge-gym bareng Coach Tegar. Buset, pulangnya kaki gemeteran, tapi paginya badan enteng banget parah!",
                "expression": "happy",
                "playerExpression": "happy"
            },
            {
                "text": "Eh menurutmu habis lulus nanti enakan kuliah sambil kerja part-time apa langsung tancap gas kerja full-time nih?",
                "expression": "thinking",
                "playerExpression": "thinking"
            },
            {
                "text": "Btw kalau di tasmu ada gorengan atau coklat nganggur, sini dong bagi sahabatmu yang kelaparan ini, wkwk!",
                "expression": "happy",
                "playerExpression": "happy"
            },
            {
                "text": "Info orang dalem nih: kalau kamu doa dulu di Masjid Al-Harmoni ambil Berkah Ilmu, 3 kali latihan selanjutnya statnya langsung dikali dua!",
                "expression": "proud",
                "playerExpression": "surprised"
            }
        ],
        "nodes": {
            "start": {
                "id": "start",
                "speaker": "npc",
                "text": "Woy {player}! Nanti pulang sekolah gaskeun ke Game Center yuk? Ada mesin arcade baru nih, anti wacana club!",
                "expression": "happy",
                "playerExpression": "neutral",
                "choices": [
                    {
                        "text": "Gaskeun Bud! Ikut mabar arcade (Rp25.000)",
                        "requires": {"minCash": 25000},
                        "disabledReason": "Kas belum cukup (butuh Rp25.000)",
                        "next": "accept_arcade",
                        "effects": [
                            {"type": "ledger_expense", "categoryId": "BEBAN_HIBURAN", "amount": 25000, "description": "Main arcade bareng Budi"},
                            {"type": "start_activity", "activityId": "main_game"},
                            {"type": "map_transition", "targetMap": "game_center", "targetSpawn": "default"}
                        ]
                    },
                    {
                        "text": "Mending nongkrong gratis di perpus aja yuk, adem!",
                        "next": "suggest_library",
                        "effects": [
                            {"type": "start_activity", "activityId": "baca_perpus"},
                            {"type": "set_flag", "flagKey": "peer_pressure_wise", "value": True}
                        ]
                    },
                    {
                        "text": "Skip dulu Bud, dompet lagi mode hemat buat nabung nih.",
                        "next": "decline_saving",
                        "effects": [
                            {"type": "set_flag", "flagKey": "savings_priority", "value": True}
                        ]
                    }
                ]
            },
            "accept_arcade": {
                "id": "accept_arcade",
                "speaker": "npc",
                "text": "Nah gitu dong, baru temen gue! Siap-siap kalah di Street Fighter ya, tapi jangan sampai lupa waktu juga lho!",
                "next": None,
                "expression": "proud",
                "playerExpression": "happy"
            },
            "suggest_library": {
                "id": "suggest_library",
                "speaker": "npc",
                "text": "Eh boleh juga sih, sekalian ngadem! Kemarin aku lihat ada komik edukasi sama buku soal ujian baru di rak belakang. Hemat pula!",
                "next": None,
                "expression": "thinking",
                "playerExpression": "happy"
            },
            "decline_saving": {
                "id": "decline_saving",
                "speaker": "npc",
                "text": "Wih salut deh, kuat banget imanmu nahan godaan jajan! Nanti kalau target tabunganmu udah aman, baru kita gas mabar lagi ya!",
                "next": None,
                "expression": "proud",
                "playerExpression": "proud"
            }
        }
    },

    "dia_rani_game.json": {
        "id": "dia_rani_game",
        "npcId": "npc_rani",
        "npcName": "Rani",
        "portrait": "assets/portraits/portrait_teman_p.png",
        "timeGreetings": {
            "pagi": "Hai {player}! Pagi-pagi udah semangat aja nih!",
            "siang": "Eh {player}! Udah makan siang belum? Jangan telat makan ih!",
            "sore": "Sore {player}! Langit sore ini cakep banget ya!",
            "malam": "Malam {player}! Lampu Kota Harmoni aesthetic banget kalau malam!"
        },
        "variedChats": [
            {
                "text": "Sumpah ya, tiap lewat Distrik Timur aku makin nggak sabar lulus SMA! Pengen banget lolos beasiswa penuh di Universitas Harmoni.",
                "expression": "happy",
                "playerExpression": "happy"
            },
            {
                "text": "Pro-tip dari aku nih: baca buku di Perpustakaan Sekolah naikin Kecerdasan jauh lebih ngebut daripada belajar sendirian di kamar!",
                "expression": "proud",
                "playerExpression": "surprised"
            },
            {
                "text": "Kamu udah pernah mampir ke Toko Cantik Mbak Maya belum? Serius deh, rawat penampilan itu ngaruh banget buat percaya diri pas wawancara nanti!",
                "expression": "happy",
                "playerExpression": "thinking"
            },
            {
                "text": "Kalau lagi capek mikirin nilai, coba jalan-jalan pas malam dekat Masjid. Kunang-kunangnya bikin mood langsung balik!",
                "expression": "happy",
                "playerExpression": "happy"
            }
        ],
        "nodes": {
            "start": {
                "id": "start",
                "speaker": "npc",
                "text": "Eh {player}! Ketemu juga nih! Aku lagi ngejar skor buat turnamen rhythm antarkelas, tapi tetap bagi waktu buat belajar kok, hehe.",
                "expression": "surprised",
                "playerExpression": "happy",
                "choices": [
                    {
                        "text": "Wih gokil! Semangat Ran, fix juara satu nih!",
                        "next": "cheer_rani"
                    },
                    {
                        "text": "Keren sih, tapi budget koinnya aman kan Ran?",
                        "next": "budget_advice"
                    },
                    {
                        "text": "Oke deh, aku lanjut keliling dulu ya Ran!",
                        "next": "goodbye"
                    }
                ]
            },
            "cheer_rani": {
                "id": "cheer_rani",
                "speaker": "npc",
                "text": "Aamiin, makasih banyak {player}! Doain ya, kalau menang hadiahnya mau langsung aku masukin celengan buat persiapan kuliah!",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            },
            "budget_advice": {
                "id": "budget_advice",
                "speaker": "npc",
                "text": "Aman dong! Aku udah kunci jatah hiburan cuma Rp20.000 seminggu. Kalau udah habis ya stop, anti boncos club!",
                "next": None,
                "expression": "proud",
                "playerExpression": "proud"
            },
            "goodbye": {
                "id": "goodbye",
                "speaker": "npc",
                "text": "Sip {player}! Jangan lupa istirahat cukup ya, sampai ketemu lagi!",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            }
        }
    },

    "dia_ibu_home.json": {
        "id": "dia_ibu_home",
        "npcId": "npc_ibu",
        "npcName": "Ibu",
        "portrait": "assets/portraits/portrait_ibu.png",
        "timeGreetings": {
            "pagi": "Pagi, Nak! Udah rapi aja anak Ibu!",
            "siang": "Eh udah pulang, Nak? Panas banget ya di luar?",
            "sore": "Sore {player}, capek nggak seharian tadi?",
            "malam": "Udah malam lho, Nak. Jangan begadang main HP terus ya!"
        },
        "variedChats": [
            {
                "text": "Makan di rumah itu gratis, sehat, terus bikin uang sakumu awet lho, {player}. Kalau lapar langsung ke meja makan aja, Ibu selalu masakin!",
                "expression": "happy",
                "playerExpression": "happy"
            },
            {
                "text": "Rasanya baru kemarin Ibu anter kamu masuk SD, eh sekarang udah kelas 12 aja. Ibu bangga lihat kamu makin mandiri.",
                "expression": "proud",
                "playerExpression": "happy"
            },
            {
                "text": "Kalau kepala lagi mumet mikirin pelajaran, mampir sebentar ke Masjid Al-Harmoni sebelah ya Nak. Habis doa biasanya hati jadi plong.",
                "expression": "thinking",
                "playerExpression": "thinking"
            },
            {
                "text": "Jangan lupa sisihin uang ke Celengan Ayam di awal bulan ya! Kalau nunggu sisa akhir bulan, biasanya keburu habis buat jajan, hehe.",
                "expression": "happy",
                "playerExpression": "surprised"
            }
        ],
        "nodes": {
            "start": {
                "id": "start",
                "speaker": "npc",
                "text": "Eh {player}, udah siap berangkat? Jangan buru-buru amat dong, cek dulu tas sama uang sakumu udah beres belum!",
                "expression": "happy",
                "playerExpression": "neutral",
                "choices": [
                    {
                        "text": "Bu, mau ambil uang saku bulan ini dong!",
                        "next": "allowance_given",
                        "requires": {"flagNot": "received_allowance_month1"},
                        "disabledReason": "(Uang saku bulan ini sudah diambil)"
                    },
                    {
                        "text": "Ibu masak apa nih hari ini? Wangi banget!",
                        "next": "ask_breakfast"
                    },
                    {
                        "text": "Aku pamit berangkat dulu ya Bu, doain lancar!",
                        "next": "say_goodbye"
                    }
                ]
            },
            "allowance_given": {
                "id": "allowance_given",
                "speaker": "npc",
                "text": "Nih uang saku Rp1.000.000 buat sebulan penuh. Atur baik-baik ya Nak — langsung bikin anggarannya di HP atau meja belajar biar nggak bablas!",
                "expression": "proud",
                "playerExpression": "happy",
                "effects": [
                    {"type": "grant_allowance"},
                    {"type": "set_flag", "flagKey": "received_allowance_month1", "value": True}
                ],
                "choices": [
                    {
                        "text": "Siap Bu! Aku langsung atur anggarannya sekarang.",
                        "next": "budget_reminder",
                        "effects": [{"type": "open_budget"}]
                    },
                    {
                        "text": "Makasih banyak ya Bu, sayang Ibu!",
                        "next": "end_conversation"
                    }
                ]
            },
            "budget_reminder": {
                "id": "budget_reminder",
                "speaker": "npc",
                "text": "Nah, pinter! Inget ya, masukin dulu sebagian ke Celengan Ayam sebelum tergoda jajan di luar.",
                "next": None,
                "expression": "proud",
                "playerExpression": "happy"
            },
            "ask_breakfast": {
                "id": "ask_breakfast",
                "speaker": "npc",
                "text": "Ada lontong sayur hangat kesukaanmu di meja makan! Makan dulu gih, biar nggak lemes di jalan.",
                "expression": "happy",
                "playerExpression": "happy",
                "choices": [
                    {
                        "text": "Wah mantap! Aku sarapan dulu ya Bu.",
                        "next": None,
                        "effects": [{"type": "start_activity", "activityId": "sarapan_rumah"}]
                    },
                    {
                        "text": "Nanti aja deh Bu, aku masih kenyang.",
                        "next": None
                    }
                ]
            },
            "say_goodbye": {
                "id": "say_goodbye",
                "speaker": "npc",
                "text": "Hati-hati di jalan ya Nak! Jangan ngebut, terus cek bensin motormu biar nggak dorong di tengah jalan!",
                "next": None,
                "expression": "thinking",
                "playerExpression": "happy"
            },
            "end_conversation": {
                "id": "end_conversation",
                "speaker": "npc",
                "text": "Sama-sama sayang! Semangat sekolahnya hari ini ya!",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            }
        }
    },

    "dia_ayah_home.json": {
        "id": "dia_ayah_home",
        "npcId": "npc_ayah",
        "npcName": "Ayah",
        "portrait": "assets/portraits/portrait_ayah.png",
        "timeGreetings": {
            "pagi": "Pagi, {player}! Kopi Ayah udah siap, kamu udah siap belum?",
            "siang": "Eh siang, Nak! Gimana sekolah hari ini, seru?",
            "sore": "Sore, Nak! Wah kelihatannya produktif banget nih hari ini.",
            "malam": "Malam {player}! Yuk santai sebentar, evaluasi hari ini."
        },
        "variedChats": [
            {
                "text": "Ayah lihat kamu rajin banget ngembangin diri — belajar iya, olahraga iya. Nah itu baru modal keren buat masa depan!",
                "expression": "proud",
                "playerExpression": "happy"
            },
            {
                "text": "Nanti habis lulus SMA, mau kuliah pakai beasiswa atau langsung kerja dua-duanya oke banget. Kuncinya cuma satu: konsisten!",
                "expression": "happy",
                "playerExpression": "thinking"
            },
            {
                "text": "Coba deh sering-sering intip aplikasi Dompet di HP-mu. Orang yang jago ngatur duit itu selalu tahu uangnya lari ke mana.",
                "expression": "thinking",
                "playerExpression": "thinking"
            },
            {
                "text": "Kalau nanti kamu udah mulai sewa tempat tinggal sendiri, bandingin dulu harga Kos sama Apartemen sama pemasukanmu ya. Jangan sampai besar pasak daripada tiang!",
                "expression": "proud",
                "playerExpression": "happy"
            }
        ],
        "nodes": {
            "start": {
                "id": "start",
                "speaker": "npc",
                "text": "Pagi, {player}! Udah cek motor sama isi dompet? Anak SMA keren itu yang siap sebelum berangkat, haha!",
                "expression": "happy",
                "playerExpression": "happy",
                "choices": [
                    {
                        "text": "Yah, bagi tips dong biar uang saku nggak cepat habis!",
                        "next": "financial_tip"
                    },
                    {
                        "text": "Bensin motorku kira-kira masih aman nggak ya Yah?",
                        "next": "motor_tip"
                    },
                    {
                        "text": "Aku berangkat dulu ya Yah, doain lancar!",
                        "next": "goodbye"
                    }
                ]
            },
            "financial_tip": {
                "id": "financial_tip",
                "speaker": "npc",
                "text": "Gampang sebenarnya: setiap keluar uang, langsung cek catatan di Dompet HP. Begitu kelihatan angka jajanmu, biasanya kamu langsung otomatis ngerem sendiri, haha!",
                "expression": "proud",
                "playerExpression": "happy",
                "choices": [
                    {"text": "Haha bener juga Yah, siap laksanakan!", "next": None}
                ]
            },
            "motor_tip": {
                "id": "motor_tip",
                "speaker": "npc",
                "text": "Patokannya simpel: kalau bensin udah di bawah 30%, langsung belok ke SPBU Bang Dodi. Percaya deh, dorong motor siang bolong itu nggak aesthetic sama sekali!",
                "expression": "surprised",
                "playerExpression": "happy",
                "choices": [
                    {"text": "Wkwk siap Yah, nanti aku isi bensin di jalan!", "next": None}
                ]
            },
            "goodbye": {
                "id": "goodbye",
                "speaker": "npc",
                "text": "Hati-hati di jalan ya Nak! Fokus belajar, tapi jangan lupa nikmati masa SMA-mu juga.",
                "next": None,
                "expression": "proud",
                "playerExpression": "happy"
            }
        }
    },

    "dia_sri_kantin.json": {
        "id": "dia_sri_kantin",
        "npcId": "npc_sri",
        "npcName": "Ibu Sri",
        "portrait": "assets/portraits/portrait_penjual_kantin.png",
        "timeGreetings": {
            "pagi": "Eh pagi {player}! Belum sarapan ya? Sini merapat!",
            "siang": "Siang sayang! Ayo makan siang dulu, nasi kuning masih ngebul!",
            "sore": "Sore {player}, kantin bentar lagi beres-beres nih, mau jajan dulu?",
            "malam": "Halo {player}, masih semangat aja nih!"
        },
        "variedChats": [
            {
                "text": "Nasi kuning sama bakso buatan Ibu Sri tuh rahasia anak-anak biar nggak ngantuk pas pelajaran jam terakhir, lho!",
                "expression": "happy",
                "playerExpression": "happy"
            },
            {
                "text": "Jajan boleh banget, tapi inget dompet juga ya Nak! Beli yang bikin kenyang beneran, bukan cuma lapar mata.",
                "expression": "thinking",
                "playerExpression": "thinking"
            },
            {
                "text": "Ibu lihat angkatanmu tahun ini kompak-kompak banget. Ibu doain semua lulus mulus, sukses kuliah sama kerjanya nanti!",
                "expression": "proud",
                "playerExpression": "happy"
            }
        ],
        "nodes": {
            "start": {
                "id": "start",
                "speaker": "npc",
                "text": "Eh jagoan {player}! Mau jajan apa nih? Gorengan baru diangkat, nasi kuning juga masih hangat — harga dijamin ramah kantong pelajar!",
                "expression": "happy",
                "playerExpression": "happy",
                "choices": [
                    {
                        "text": "Lihat semua menu kantin dong Bu Sri!",
                        "next": None,
                        "effects": [{"type": "open_shop", "shopId": "kantin_sekolah"}]
                    },
                    {
                        "text": "Pesan Nasi Kuning Komplit satu Bu! (Rp12.000)",
                        "requires": {"minCash": 12000},
                        "disabledReason": "Kas belum cukup (butuh Rp12.000)",
                        "next": "buy_food",
                        "effects": [
                            {"type": "ledger_expense", "categoryId": "BEBAN_JAJAN", "amount": 12000, "description": "Makan siang nasi kuning kantin"},
                            {"type": "inventory_add", "itemId": "nasi_kuning", "count": 1},
                            {"type": "start_activity", "activityId": "makan_kantin"}
                        ]
                    },
                    {
                        "text": "Es Teh / Teh Manis Hangat satu Bu! (Rp3.000)",
                        "requires": {"minCash": 3000},
                        "disabledReason": "Kas belum cukup (butuh Rp3.000)",
                        "next": "buy_drink",
                        "effects": [
                            {"type": "ledger_expense", "categoryId": "BEBAN_JAJAN", "amount": 3000, "description": "Minum teh manis kantin"},
                            {"type": "inventory_add", "itemId": "es_teh", "count": 1}
                        ]
                    },
                    {
                        "text": "Lagi lihat-lihat dulu Bu Sri, nanti aku balik lagi!",
                        "next": "just_browsing"
                    }
                ]
            },
            "buy_food": {
                "id": "buy_food",
                "speaker": "npc",
                "text": "Nih nasi kuning spesial plus sambel dikit! Habisin ya biar otak makin encer buat ikut pelajaran!",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            },
            "buy_drink": {
                "id": "buy_drink",
                "speaker": "npc",
                "text": "Seger nih teh manisnya! Makasih ya {player}, sering-sering mampir!",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            },
            "just_browsing": {
                "id": "just_browsing",
                "speaker": "npc",
                "text": "Santai aja Nak! Kalau perut udah keroncongan, langsung panggil Ibu Sri ya!",
                "next": None,
                "expression": "happy",
                "playerExpression": "neutral"
            }
        }
    },

    "dia_maya_minimarket.json": {
        "id": "dia_maya_minimarket",
        "npcId": "npc_kasir_mini",
        "npcName": "Rian",
        "portrait": "assets/portraits/portrait_kasir_minimarket.png",
        "timeGreetings": {
            "pagi": "Selamat datang di Mini Mart~ eh elu lagi {player}, pagi amat!",
            "siang": "Yoo {player}! Panas ya di luar? Ngadem dulu di sini gratis kok!",
            "sore": "Sore {player}! Cari cemilan atau mau fotokopi tugas nih?",
            "malam": "Malam {player}! Shift malem nih, untung ada yang mampir!"
        },
        "variedChats": [
            {
                "text": "Jujur ya sebagai anak kasir, aku sering lihat orang masuk cuma mau beli air mineral, keluarnya bawa 5 snack. Bedain butuh sama pengen ya, {player}!",
                "expression": "thinking",
                "playerExpression": "happy"
            },
            {
                "text": "Eh snack sama minuman di sini bisa kamu kasih jadi hadiah ke teman atau orang tua lho. Lumayan banget buat naikin keakraban!",
                "expression": "happy",
                "playerExpression": "surprised"
            },
            {
                "text": "Kerja jaga kasir gini lumayan banget buat ngelatih Komunikasi sama sabar hadapin pelanggan. Cocok buat latihan kerja sambilan pas kuliah nanti!",
                "expression": "proud",
                "playerExpression": "thinking"
            }
        ],
        "nodes": {
            "start": {
                "id": "start",
                "speaker": "npc",
                "text": "Selamat datang di Mini Mart Harmoni~ Eh {player}! Mau cari cemilan, beli alat tulis, atau fotokopi catatan yang mepet deadline nih?",
                "expression": "happy",
                "playerExpression": "neutral",
                "choices": [
                    {
                        "text": "Buka katalog belanja Mini Mart dong, Rian!",
                        "next": None,
                        "effects": [{"type": "open_shop", "shopId": "minimarket"}]
                    },
                    {
                        "text": "Ambil Roti & Air Mineral paket hemat (Rp8.000)",
                        "requires": {"minCash": 8000},
                        "disabledReason": "Kas belum cukup (butuh Rp8.000)",
                        "next": "buy_snack",
                        "effects": [
                            {"type": "ledger_expense", "categoryId": "BEBAN_JAJAN", "amount": 8000, "description": "Beli roti dan air mineral di minimarket"},
                            {"type": "inventory_add", "itemId": "roti_isi", "count": 1},
                            {"type": "start_activity", "activityId": "beli_snack_mini"}
                        ]
                    },
                    {
                        "text": "Beli Buku Tulis & Pulpen (Rp7.500)",
                        "requires": {"minCash": 7500},
                        "disabledReason": "Kas belum cukup (butuh Rp7.500)",
                        "next": "buy_stationery",
                        "effects": [
                            {"type": "ledger_expense", "categoryId": "BEBAN_PENDIDIKAN", "amount": 7500, "description": "Beli buku tulis & pulpen"}
                        ]
                    },
                    {
                        "text": "Fotokopi catatan pelajaran (Rp2.000)",
                        "requires": {"minCash": 2000},
                        "disabledReason": "Kas belum cukup (butuh Rp2.000)",
                        "next": "photocopy",
                        "effects": [
                            {"type": "ledger_expense", "categoryId": "BEBAN_PENDIDIKAN", "amount": 2000, "description": "Fotokopi catatan sekolah"}
                        ]
                    },
                    {
                        "text": "Cuma numpang ngadem sambil lihat-lihat dulu, Rian.",
                        "next": "just_browsing"
                    }
                ]
            },
            "buy_snack": {
                "id": "buy_snack",
                "speaker": "npc",
                "text": "Sip, roti sama air mineralnya udah masuk tas! Pilihan hemat nan bergizi nih, mantap!",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            },
            "buy_stationery": {
                "id": "buy_stationery",
                "speaker": "npc",
                "text": "Ini buku sama pulpennya. Gas terus belajarnya, awas pulpennya jangan sampai ilang dipinjem temen!",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            },
            "photocopy": {
                "id": "photocopy",
                "speaker": "npc",
                "text": "Beres! Hasil fotokopinya jernih nggak burik. Semoga ulangannya dapet 100 ya!",
                "next": None,
                "expression": "proud",
                "playerExpression": "happy"
            },
            "just_browsing": {
                "id": "just_browsing",
                "speaker": "npc",
                "text": "Santai aja bro/sis, AC-nya dingin kok. Kalau udah nemu yang dicari tinggal panggil aku di kasir!",
                "next": None,
                "expression": "neutral",
                "playerExpression": "happy"
            }
        }
    },

    "dia_cindy_kosmetik.json": {
        "id": "dia_cindy_kosmetik",
        "npcId": "npc_mbak_maya",
        "npcName": "Mbak Maya",
        "portrait": "assets/portraits/portrait_penjaga_kosmetik.png",
        "timeGreetings": {
            "pagi": "Halooo bestie! Pagi-pagi udah glowing aja nih!",
            "siang": "Siang {player}! Habis panas-panasan ya? Sini adem dulu!",
            "sore": "Sore {player}! Mau self-care tipis-tipis habis sekolah?",
            "malam": "Malam {player}! Jangan skip skincare malam ya bestie!"
        },
        "variedChats": [
            {
                "text": "Rawat diri itu nggak harus bikin dompet nangis kok! Coba deh perawatan di meja cermin sebelah, Penampilanmu langsung naik +5!",
                "expression": "happy",
                "playerExpression": "surprised"
            },
            {
                "text": "Percaya deh sama Mbak: pas udah masuk dunia kuliah atau interview kerja nanti, penampilan rapi & percaya diri itu nilai plus gede banget!",
                "expression": "proud",
                "playerExpression": "thinking"
            },
            {
                "text": "Tips paling murah tapi ampuh buat kulit sehat: pakai sunscreen tiap pagi sama banyakin minum air putih ya, {player}!",
                "expression": "happy",
                "playerExpression": "happy"
            }
        ],
        "nodes": {
            "start": {
                "id": "start",
                "speaker": "npc",
                "text": "Halooo {player}! Welcome to Toko Cantik! Mau cari skincare ramah kantong pelajar atau pengen konsultasi glow-up tipis-tipis nih?",
                "expression": "happy",
                "playerExpression": "happy",
                "choices": [
                    {
                        "text": "Buka katalog produk Toko Cantik dong, Mbak Maya!",
                        "next": None,
                        "effects": [{"type": "open_shop", "shopId": "toko_kosmetik"}]
                    },
                    {
                        "text": "Beli paket Lip Balm & Sunscreen Remaja (Rp25.000)",
                        "requires": {"minCash": 25000},
                        "disabledReason": "Kas belum cukup (butuh Rp25.000)",
                        "next": "buy_skincare",
                        "effects": [
                            {"type": "ledger_expense", "categoryId": "BEBAN_PRIBADI", "amount": 25000, "description": "Beli lip balm & sunscreen remaja"},
                            {"type": "start_activity", "activityId": "konsultasi_skincare"}
                        ]
                    },
                    {
                        "text": "Coba tester pelembab kulit dulu dong Mbak (Gratis)",
                        "next": "test_product",
                        "effects": [{"type": "start_activity", "activityId": "konsultasi_skincare"}]
                    },
                    {
                        "text": "Cuma cuci mata lihat etalase dulu ya, Mbak Maya!",
                        "next": "just_browsing"
                    }
                ]
            },
            "buy_skincare": {
                "id": "buy_skincare",
                "speaker": "npc",
                "text": "Best choice banget! Lindungi kulit dari matahari sejak SMA itu investasi jangka panjang. Dijamin makin pede deh!",
                "next": None,
                "expression": "proud",
                "playerExpression": "happy"
            },
            "test_product": {
                "id": "test_product",
                "speaker": "npc",
                "text": "Silakan oles di punggung tangan ya! Ringan banget kan? Merawat diri nggak harus langsung beli mahal kok!",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            },
            "just_browsing": {
                "id": "just_browsing",
                "speaker": "npc",
                "text": "Bebas bestie, santai aja keliling lihat-lihat! Kalau bingung pilih shade atau produk, langsung colek Mbak Maya ya!",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            }
        }
    },

    "dia_doni_spbu.json": {
        "id": "dia_doni_spbu",
        "npcId": "npc_bang_dodi",
        "npcName": "Bang Dodi",
        "portrait": "assets/portraits/portrait_petugas_spbu.png",
        "timeGreetings": {
            "pagi": "Pagi bosku! Gaspol tapi tetep santai ya!",
            "siang": "Siang panas-panas gini tetep semangat bos {player}!",
            "sore": "Sore bos muda! Tangki bensin masih aman?",
            "malam": "Malam bos! Hati-hati di jalan, lampu motor nyalain ya!"
        },
        "variedChats": [
            {
                "text": "Saran dari Abang nih: jangan tunggu indikator bensin kedip merah baru mampir. Dorong motor tuh bikin betis keras tapi malu dilihat gebetan, wkwk!",
                "expression": "happy",
                "playerExpression": "happy"
            },
            {
                "text": "Kota Harmoni makin gede aja nih sampai ke Distrik Timur! Naik motor [V] bikin mobilitasmu jauh lebih sat-set.",
                "expression": "proud",
                "playerExpression": "happy"
            },
            {
                "text": "Abang suka lihat anak-anak habis nge-gym di sebelah langsung nenggak minuman isotonik dingin. Seger bener kayaknya!",
                "expression": "happy",
                "playerExpression": "thinking"
            }
        ],
        "nodes": {
            "start": {
                "id": "start",
                "speaker": "npc",
                "text": "Siap bosku {player}! Mulai dari nol ya~ Mau isi bensin full tank atau sekalian cek angin ban motor?",
                "expression": "happy",
                "playerExpression": "neutral",
                "choices": [
                    {
                        "text": "Isi Bensin (Pilih Nominal / Full Tank)",
                        "next": None,
                        "effects": [{"type": "open_shop", "shopId": "spbu"}]
                    },
                    {
                        "text": "Isi Pertalite 2 Liter aja Bang (Rp20.000)",
                        "requires": {"minCash": 20000},
                        "disabledReason": "Kas belum cukup (butuh Rp20.000)",
                        "next": "fill_gas",
                        "effects": [
                            {"type": "ledger_expense", "categoryId": "BEBAN_TRANSPORT", "amount": 20000, "description": "Isi bensin motor 2 liter di SPBU"},
                            {"type": "refuel", "percent": 40, "amount": 20000},
                            {"type": "start_activity", "activityId": "isi_bensin_motor"}
                        ]
                    },
                    {
                        "text": "Cek tekanan & tambah angin ban dong Bang (Gratis)",
                        "next": "pump_air",
                        "effects": [{"type": "start_activity", "activityId": "pompa_angin_ban"}]
                    },
                    {
                        "text": "Bensin masih aman Bang Dodi, numpang lewat doang!",
                        "next": "just_passing"
                    }
                ]
            },
            "fill_gas": {
                "id": "fill_gas",
                "speaker": "npc",
                "text": "Sip, beres bosku! Bensin udah ngisi mantap. Jangan lupa klik helm, jangan ngebut kayak mau balapan MotoGP ya!",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            },
            "pump_air": {
                "id": "pump_air",
                "speaker": "npc",
                "text": "Udah pas 30 psi depan-belakang! Ban yang anginnya pas bikin tarikan enteng dan bensin makin irit lho.",
                "next": None,
                "expression": "proud",
                "playerExpression": "happy"
            },
            "just_passing": {
                "id": "just_passing",
                "speaker": "npc",
                "text": "Siap bosku! Hati-hati di jalan, kalau bensin udah tipis langsung belok ke sini ya!",
                "next": None,
                "expression": "happy",
                "playerExpression": "neutral"
            }
        }
    },

    "dia_riko_game.json": {
        "id": "dia_riko_game",
        "npcId": "npc_operator_game",
        "npcName": "Kak Riko",
        "portrait": "assets/portraits/portrait_penjaga_game.png",
        "timeGreetings": {
            "pagi": "Yo pagi player! Belum jam sekolah udah login aja nih?",
            "siang": "Siang {player}! PC dingin, koneksi anti-lag, siap push rank?",
            "sore": "Sore {player}! Arena lagi rame nih, waktunya clutch!",
            "malam": "Malam! Lampu neon Pixel Arena makin kerasa vibes esports-nya kan?"
        },
        "variedChats": [
            {
                "text": "Banyak yang ngira main game cuma buang waktu, padahal main co-op terukur di sini langsung ngasah Kerja Tim (+5), Komunikasi (+4), plus strategi Kecerdasan (+2)!",
                "expression": "proud",
                "playerExpression": "surprised"
            },
            {
                "text": "Tapi tetep pegang aturan pro-player ya: main sesuai pos anggaran Hiburan. Jangan sampai kalah sama FOMO top-up terus akhir bulan makan angin!",
                "expression": "thinking",
                "playerExpression": "happy"
            },
            {
                "text": "Eh bocoran nih: kalau udah lulus SMA nanti, kamu bisa daftar jadi Kru Event & Turnamen part-time sambil kuliah lho. Gajinya lumayan!",
                "expression": "happy",
                "playerExpression": "surprised"
            }
        ],
        "nodes": {
            "start": {
                "id": "start",
                "speaker": "npc",
                "text": "Yo {player}! Welcome to Pixel Arena! Koneksi hijau, frame rate mulus — mau solo arcade, nonton scrim esports, atau pesan snack kafe dulu?",
                "expression": "happy",
                "playerExpression": "happy",
                "choices": [
                    {
                        "text": "Buka menu snack & minuman kafe dong Kak!",
                        "next": None,
                        "effects": [{"type": "open_shop", "shopId": "game_center_kafe"}]
                    },
                    {
                        "text": "Sewa mesin arcade 1 jam Kak! (Rp20.000)",
                        "requires": {"minCash": 20000},
                        "disabledReason": "Kas belum cukup (butuh Rp20.000)",
                        "next": "play_game",
                        "effects": [
                            {"type": "ledger_expense", "categoryId": "BEBAN_HIBURAN", "amount": 20000, "description": "Main game arcade 1 jam"},
                            {"type": "start_activity", "activityId": "main_game"}
                        ]
                    },
                    {
                        "text": "Nonton tim sekolah tanding esports (Gratis / 30 Mnt)",
                        "next": "watch_tournament",
                        "effects": [{"type": "start_activity", "activityId": "nonton_turnamen"}]
                    },
                    {
                        "text": "Cuma mampir liat-liat dulu ya Kak Riko.",
                        "next": "just_looking"
                    }
                ]
            },
            "play_game": {
                "id": "play_game",
                "speaker": "npc",
                "text": "Nih koinnya! GLHF (Good Luck Have Fun) ya! Inget waktu, jangan sampai PR keteteran gara-gara ngejar high score!",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            },
            "watch_tournament": {
                "id": "watch_tournament",
                "speaker": "npc",
                "text": "Gokil kan comeback-nya barusan?! Nonton gratis gini lumayan banget buat belajar komunikasi tim dan baca strategi!",
                "next": None,
                "expression": "proud",
                "playerExpression": "happy"
            },
            "just_looking": {
                "id": "just_looking",
                "speaker": "npc",
                "text": "Siap santai aja! Kapan pun mau mabar atau butuh temen sparring, langsung colek Kak Riko di meja operator!",
                "next": None,
                "expression": "happy",
                "playerExpression": "neutral"
            }
        }
    },

    "dia_pak_anto_hub.json": {
        "id": "dia_pak_anto_hub",
        "npcId": "npc_pak_anto",
        "npcName": "Pak Anto",
        "portrait": "assets/portraits/portrait_pak_anto.png",
        "timeGreetings": {
            "pagi": "Wah pagi {player}! Rajin amat udah keluar rumah!",
            "siang": "Siang {player}! Ramai banget ya Kota Harmoni hari ini.",
            "sore": "Sore {player}! Bentar lagi lampu-lampu jalan pada nyala nih, cakep!",
            "malam": "Malam {player}! Adem banget kan suasana malam kota kita?"
        },
        "variedChats": [
            {
                "text": "Coba deh jalan agak ke timur: ada Universitas Harmoni, Gedung Perkantoran, Rumah Kos, sampai Apartemen! Makin maju kota kita.",
                "expression": "proud",
                "playerExpression": "happy"
            },
            {
                "text": "Sekarang kamu bebas jalan-jalan lihat gedung di Distrik Timur, tapi pintunya baru kebuka begitu kamu resmi lulus SMA nanti!",
                "expression": "thinking",
                "playerExpression": "thinking"
            },
            {
                "text": "Kalau malam tiba, coba jalan dekat taman sama Masjid — lampu jalan nyala hangat, terus kadang muncul kunang-kunang kecil!",
                "expression": "happy",
                "playerExpression": "happy"
            },
            {
                "text": "Sering-sering mampir ke Masjid Al-Harmoni dekat rumahmu ya, Ustadz Farhan itu asik banget diajak ngobrol sama anak muda.",
                "expression": "happy",
                "playerExpression": "happy"
            }
        ],
        "nodes": {
            "start": {
                "id": "start",
                "speaker": "npc",
                "text": "Eh {player}! Lagi jalan santai keliling Kota Harmoni atau ada tujuan khusus nih? Kalau bingung lokasi, tanya Pak Anto aja — hafal luar kepala!",
                "expression": "happy",
                "playerExpression": "neutral",
                "choices": [
                    {
                        "text": "Pak, tempat-tempat penting di kota ada di mana aja ya?",
                        "next": "town_tips"
                    },
                    {
                        "text": "Bagi wejangan biar nggak boros dong Pak Anto!",
                        "next": "financial_tips"
                    },
                    {
                        "text": "Siap Pak Anto, aku lanjut keliling dulu ya!",
                        "next": "farewell"
                    }
                ]
            },
            "town_tips": {
                "id": "town_tips",
                "speaker": "npc",
                "text": "Gampang! Barat ada SMA Negeri 1, dekat rumah ada Masjid Al-Harmoni & Gym, di tengah ada Mini Mart & Toko Cantik, selatan ada SPBU sama Game Center. Nah ujung timur itu Distrik Pasca-SMA!",
                "next": None,
                "expression": "proud",
                "playerExpression": "happy"
            },
            "financial_tips": {
                "id": "financial_tips",
                "speaker": "npc",
                "text": "Rahasia orang tua biar dompet nggak bocor: dahulukan perut kenyang sama bensin aman sebelum kalap jajan hiburan. Simpel tapi manjur!",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            },
            "farewell": {
                "id": "farewell",
                "speaker": "npc",
                "text": "Oke {player}, hati-hati di jalan ya! Kalau nyebrang tengok kanan kiri dulu!",
                "next": None,
                "expression": "happy",
                "playerExpression": "neutral"
            }
        }
    },

    "dia_coach_gym.json": {
        "id": "dia_coach_gym",
        "npcId": "npc_coach_tegar",
        "npcName": "Coach Tegar",
        "portrait": "assets/portraits/portrait_coach_tegar.png",
        "timeGreetings": {
            "pagi": "YO PAGI CHAMPS! Udah siap bakar semangat hari ini?!",
            "siang": "SIANG JUARA! Jangan kendor meski matahari terik!",
            "sore": "SORE {player}! Jam paling gacor buat bentuk otot dan stamina!",
            "malam": "MALAM CHAMPS! Habis aktivitas masih nyempetin latihan, RESPECT!"
        },
        "variedChats": [
            {
                "text": "Inget rumus emas Coach ya {player}: makin tinggi stat Kekuatanmu, makin gede juga kapasitas Energi harianmu! Jadi nggak gampang tumbang!",
                "expression": "proud",
                "playerExpression": "surprised"
            },
            {
                "text": "Combo paling OP di kota ini: doa ambil Berkah Ilmu 2x di Masjid Al-Harmoni, lalu langsung angkat beban di sini — hasilnya DOUBLE GAIN!",
                "expression": "happy",
                "playerExpression": "happy"
            },
            {
                "text": "Habis lulus SMA nanti, fisik prima itu buka peluang jadi Personal Trainer atau kuat ngejalanin kuliah sambil kerja sambilan tanpa tepar!",
                "expression": "proud",
                "playerExpression": "thinking"
            },
            {
                "text": "Jangan lupa sedia minuman isotonik atau pisang di tas sebelum latihan berat, biar tenaga tetap ngacir!",
                "expression": "thinking",
                "playerExpression": "happy"
            }
        ],
        "nodes": {
            "start": {
                "id": "start",
                "speaker": "npc",
                "text": "YO {player}! Welcome to Gym Harmoni! No pain no gain — otot kuat, mental baja, dompet juga harus sehat! Mau gas program latihan apa hari ini?!",
                "expression": "happy",
                "playerExpression": "happy",
                "choices": [
                    {
                        "text": "Latihan Beban Intensif (Rp15.000 · +6 Kekuatan)",
                        "requires": {"minCash": 15000},
                        "disabledReason": "(Kas kurang Rp15.000)",
                        "next": "after_train",
                        "effects": [
                            {"type": "ledger_expense", "categoryId": "gym", "amount": 15000, "description": "Latihan beban di Gym Harmoni"},
                            {"type": "start_activity", "activityId": "gym_beban"},
                            {"type": "add_affinity", "npcId": "npc_coach_tegar", "points": 10}
                        ]
                    },
                    {
                        "text": "Kardio Treadmill Bakar Kalori (Rp10.000 · +4 Kekuatan)",
                        "requires": {"minCash": 10000},
                        "disabledReason": "(Kas kurang Rp10.000)",
                        "next": "after_train",
                        "effects": [
                            {"type": "ledger_expense", "categoryId": "gym", "amount": 10000, "description": "Latihan kardio di Gym Harmoni"},
                            {"type": "start_activity", "activityId": "gym_kardio"},
                            {"type": "add_affinity", "npcId": "npc_coach_tegar", "points": 8}
                        ]
                    },
                    {
                        "text": "Sesi Privat Bareng Coach (Rp25.000 · +7 Kekuatan, +2 Kerja Tim)",
                        "requires": {"minCash": 25000},
                        "disabledReason": "(Kas kurang Rp25.000)",
                        "next": "after_coach",
                        "effects": [
                            {"type": "ledger_expense", "categoryId": "gym", "amount": 25000, "description": "Sesi privat Coach Tegar"},
                            {"type": "start_activity", "activityId": "gym_coach"},
                            {"type": "add_affinity", "npcId": "npc_coach_tegar", "points": 15}
                        ]
                    },
                    {
                        "text": "Cuma mampir nyapa dulu Coach, belum bawa baju ganti!",
                        "next": "bye"
                    }
                ]
            },
            "after_train": {
                "id": "after_train",
                "speaker": "npc",
                "text": "GOKIL! Form-mu makin rapi, {player}! Jangan lupa minum air yang banyak dan tidur cukup biar ototnya pulih maksimal!",
                "next": None,
                "expression": "proud",
                "playerExpression": "happy"
            },
            "after_coach": {
                "id": "after_coach",
                "speaker": "npc",
                "text": "BOOM! Mantap jiwa! Fokus, tenaga, sama chemistry latihan kita hari ini 10/10! Siap libas tantangan masa depan!",
                "next": None,
                "expression": "proud",
                "playerExpression": "proud"
            },
            "bye": {
                "id": "bye",
                "speaker": "npc",
                "text": "Siap champs! Gym buka dari 06:00 sampai 21:00. Kapan pun siap keringetan, Coach tunggu di sini. Stay strong!",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            }
        }
    },

    "dia_ustadz_masjid.json": {
        "id": "dia_ustadz_masjid",
        "npcId": "npc_ustadz_farhan",
        "npcName": "Ustadz Farhan",
        "portrait": "assets/portraits/portrait_ustadz_farhan.png",
        "timeGreetings": {
            "pagi": "Assalamu'alaikum, {player}. Sejuk sekali pagi ini, alhamdulillah.",
            "siang": "Assalamu'alaikum, Nak. Yuk teduh dulu di serambi masjid.",
            "sore": "Assalamu'alaikum, {player}. Indah sekali langit senja hari ini ya.",
            "malam": "Assalamu'alaikum, Nak. Tenang sekali suasana malam di masjid."
        },
        "variedChats": [
            {
                "text": "Rezeki yang paling nikmat bukan selalu yang angkanya paling besar, Nak, tapi yang cukup, berkah, dan bikin hati kita tenang.",
                "expression": "happy",
                "playerExpression": "happy"
            },
            {
                "text": "Belajar tekun di sekolah, jaga badan di gym, sampai disiplin menabung itu semua bentuk ikhtiar. Lengkapi dengan doa, insyaAllah jalannya lapang.",
                "expression": "thinking",
                "playerExpression": "thinking"
            },
            {
                "text": "Kalau kamu berdoa memohon Kelancaran Ilmu di sini, insyaAllah fokusmu jadi tajam sehingga 3 aktivitas latihan berikutnya hasilnya 2x lipat!",
                "expression": "proud",
                "playerExpression": "surprised"
            },
            {
                "text": "Jangan pernah remehkan senyum dan doa orang tua, {player}. Sering-sering mengobrol dengan Ayah dan Ibu di rumah — itu pembuka pintu rezeki paling besar.",
                "expression": "happy",
                "playerExpression": "happy"
            }
        ],
        "nodes": {
            "start": {
                "id": "start",
                "speaker": "npc",
                "text": "Assalamu'alaikum, {player}. Alhamdulillah senang lihat anak muda rajin mampir ke Masjid Al-Harmoni. Lagi ingin berdoa, menenangkan pikiran, atau ngobrol santai bareng Ustadz?",
                "expression": "happy",
                "playerExpression": "neutral",
                "choices": [
                    {
                        "text": "Saya mau berdoa & memohon berkah hari ini, Ustadz.",
                        "next": None,
                        "effects": [{"type": "open_masjid_prayer"}]
                    },
                    {
                        "text": "Boleh minta wejangan buat persiapan lulus SMA, Ustadz?",
                        "next": "advice",
                        "effects": [{"type": "add_affinity", "npcId": "npc_ustadz_farhan", "points": 10}]
                    },
                    {
                        "text": "Terima kasih Ustadz, saya pamit lanjut dulu ya.",
                        "next": "bye"
                    }
                ]
            },
            "advice": {
                "id": "advice",
                "speaker": "npc",
                "text": "Nggak usah terlalu cemas sama masa depan, {player}. Fokus aja perbaiki kebiasaan kecil hari ini: ilmu yang manfaat, akhlak yang hangat, sama hidup nggak boros. InsyaAllah kuliah maupun kerjamu nanti dimudahkan.",
                "next": None,
                "expression": "proud",
                "playerExpression": "happy"
            },
            "bye": {
                "id": "bye",
                "speaker": "npc",
                "text": "Wa'alaikumussalam, hati-hati di jalan ya Nak. Semoga setiap langkahmu hari ini selalu dalam lindungan dan berkah-Nya.",
                "next": None,
                "expression": "happy",
                "playerExpression": "happy"
            }
        }
    }
}

STORIES = {
    "ch0_prolog.json": {
        "id": "ch0_prolog",
        "number": "Bab 0",
        "title": "Pagi di Tahun Terakhir SMA",
        "bgm": "story_warm",
        "beats": [
            {
                "id": "b1",
                "image": "assets/stories/ch0_scene1_room_{gender}.png",
                "camera": "zoom_in_slow",
                "speaker": "Narator",
                "speakerType": "narrator",
                "text": "Sinar matahari pagi pelan-pelan masuk lewat jendela kamar. Angin Kota Harmoni terasa adem — resmi sudah, hari ini babak terakhir masa SMA dimulai."
            },
            {
                "id": "b2",
                "image": "assets/stories/ch0_scene1_room_{gender}.png",
                "speaker": "{player}",
                "speakerType": "player",
                "text": "Gila sih, nggak kerasa udah umur 17 tahun dan masuk kelas 12 aja... Rasanya baru kemarin orientasi, eh setahun lagi udah harus lulus dan mikirin jalan hidup sendiri."
            },
            {
                "id": "b3",
                "image": "assets/stories/ch0_scene1_room_{gender}.png",
                "speaker": "{player}",
                "speakerType": "player",
                "text": "Mau kuliah sambil kerja sambilan atau langsung kerja dan ngekos sendiri, semuanya pasti butuh skill dan tabungan dari sekarang. Oke, mulai serius deh hari ini!"
            },
            {
                "id": "b4",
                "image": "assets/stories/ch0_scene2_breakfast_{gender}.png",
                "camera": "pan_right",
                "speaker": "Ibu",
                "speakerType": "npc",
                "text": "Pagi, {player}! Sini sarapan dulu, Ibu udah bikinin nasi goreng hangat nih. Hari pertama kelas 12 nggak boleh berangkat dengan perut kosong lho ya!"
            },
            {
                "id": "b5",
                "image": "assets/stories/ch0_scene2_breakfast_{gender}.png",
                "speaker": "Ayah",
                "speakerType": "npc",
                "text": "Betul kata Ibu. Tahun ini latihan kemandirian buat kamu, Nak. Mulai bulan ini, Ayah sama Ibu kasih uang saku bulanan Rp1.000.000 — kamu sendiri yang pegang dan atur."
            },
            {
                "id": "b6",
                "image": "assets/stories/ch0_scene2_breakfast_{gender}.png",
                "speaker": "Ibu",
                "speakerType": "npc",
                "text": "Nanti ambil uang sakunya ke Ibu di dapur ya, terus langsung susun anggaran dan masukin sebagian ke Celengan Ayam. Biar pas lulus nanti kamu udah jago ngatur keuangan sendiri!"
            },
            {
                "id": "b7",
                "image": "assets/stories/ch0_scene2_breakfast_{gender}.png",
                "speaker": "{player}",
                "speakerType": "player",
                "text": "Siap, Ayah, Ibu! Tahun terakhir SMA ini bakal aku manfaatin maksimal...",
                "choices": [
                    {
                        "text": "\"Aku bakal rajin belajar & nabung ketat demi ngejar beasiswa atau karier top!\"",
                        "effects": {"stats": {"kecerdasan": 2, "finansial": 2}, "affinity": {"npc_ibu": 10, "npc_ayah": 10}},
                        "reply": {"speaker": "Ayah", "text": "Keren banget tekadnya! Ayah sama Ibu selalu dukung dan doain kamu, Nak."}
                    },
                    {
                        "text": "\"Aku juga mau upgrade fisik, komunikasi, dan nambah koneksi di kota!\"",
                        "effects": {"stats": {"kekuatan": 2, "komunikasi": 2}, "affinity": {"npc_ibu": 10, "npc_ayah": 10}},
                        "reply": {"speaker": "Ibu", "text": "Nah, setuju banget! Pintar itu penting, tapi sehat dan supel sama orang lain juga bekal besar."}
                    }
                ]
            },
            {
                "id": "b8",
                "image": "assets/stories/ch0_scene3_town_{gender}.png",
                "camera": "zoom_out_slow",
                "speaker": "Narator",
                "speakerType": "narrator",
                "text": "Di luar rumah, Kota Harmoni terbentang cerah — mulai dari SMA Negeri 1, Masjid Al-Harmoni, Gym, Game Center, sampai Distrik Timur tempat kampus, kantor, dan hunian masa depan menunggu."
            },
            {
                "id": "b9",
                "image": "assets/stories/ch0_scene3_town_{gender}.png",
                "speaker": "{player}",
                "speakerType": "player",
                "text": "Oke, gas! Setiap langkah, latihan, dan rupiah mulai hari ini bakal nentuin masa depanku!"
            }
        ]
    },

    "ch1_sekolah.json": {
        "id": "ch1_sekolah",
        "number": "Bab 1",
        "title": "Obrolan di Koridor SMA",
        "bgm": "story_warm",
        "beats": [
            {
                "id": "b1",
                "image": "assets/stories/ch1_scene1_corridor_{gender}.png",
                "camera": "zoom_in_slow",
                "speaker": "Budi",
                "speakerType": "npc",
                "text": "Woy {player}! Akhirnya kita resmi jadi senior kelas 12 juga! Gimana rasanya? Bentar lagi bukan anak putih abu-abu lagi lho kita!"
            },
            {
                "id": "b2",
                "image": "assets/stories/ch1_scene1_corridor_{gender}.png",
                "speaker": "{player}",
                "speakerType": "player",
                "text": "Jujur campur aduk sih, Bud. Seru karena bentar lagi bebas nentuin jalan sendiri, tapi agak deg-degan juga mikirin biaya sama skill."
            },
            {
                "id": "b3",
                "image": "assets/stories/ch1_scene1_corridor_{gender}.png",
                "speaker": "Budi",
                "speakerType": "npc",
                "text": "Sama banget! Kemarin aku iseng lewat Distrik Timur — Universitas Harmoni sama Gedung Perkantoran tuh megah parah, tapi ya gitu, belum boleh masuk sebelum lulus SMA."
            },
            {
                "id": "b4",
                "image": "assets/stories/ch1_scene2_future_{gender}.png",
                "camera": "pan_left",
                "speaker": "Rani",
                "speakerType": "npc",
                "text": "Eh lagi ngomongin rencana habis lulus ya? Kata kakak kelasku, semua stat kemampuan yang kita bangun dari sekarang tuh langsung kepakai buat lolos beasiswa atau ngelamar kerja nanti!"
            },
            {
                "id": "b5",
                "image": "assets/stories/ch1_scene2_future_{gender}.png",
                "speaker": "Rani",
                "speakerType": "npc",
                "text": "Nih bocorannya: baca buku di Perpustakaan sekolah naikin Kecerdasan lebih cepat daripada belajar di rumah. Terus ikut kelas langsung ngelatih Kecerdasan, Komunikasi, sama Kerja Tim sekaligus!"
            },
            {
                "id": "b6",
                "image": "assets/stories/ch1_scene2_future_{gender}.png",
                "speaker": "Budi",
                "speakerType": "npc",
                "text": "Kalau gue sih paling demen nge-gym biar stamina kuat, plus sesekali mabar di Game Center buat ngasah Kerja Tim sama Komunikasi! Kalau kamu mau fokus upgrade apa dulu nih?"
            },
            {
                "id": "b7",
                "image": "assets/stories/ch1_scene2_future_{gender}.png",
                "speaker": "{player}",
                "speakerType": "player",
                "text": "Hmm, kalau strategi utamaku sekarang sih...",
                "choices": [
                    {
                        "text": "\"Gas belajar di kelas & perpus biar tembus Beasiswa Kuliah!\"",
                        "effects": {"stats": {"kecerdasan": 3}, "affinity": {"npc_budi": 10, "npc_rani": 15}},
                        "reply": {"speaker": "Rani", "text": "Keren banget! Kalau dapet beasiswa penuh, uang kuliah gratis dan tabunganmu bisa makin kenceng naiknya!"}
                    },
                    {
                        "text": "\"Upgrade Komunikasi, Kerja Tim, sama Penampilan biar siap kerja!\"",
                        "effects": {"stats": {"komunikasi": 2, "kerjaTim": 2}, "affinity": {"npc_budi": 15, "npc_rani": 10}},
                        "reply": {"speaker": "Budi", "text": "Mantap jiwa! Kapan-kapan kita gas olahraga atau mabar co-op bareng ya!"}
                    }
                ]
            },
            {
                "id": "b8",
                "image": "assets/stories/ch1_scene2_future_{gender}.png",
                "speaker": "Narator",
                "speakerType": "narrator",
                "text": "Bel masuk berbunyi di sepanjang koridor SMA Negeri 1. Tahun terakhir baru saja dimulai — penuh peluang, tawa bareng sahabat, dan keputusan besar yang menanti."
            }
        ]
    },

    "ch2_masjid.json": {
        "id": "ch2_masjid",
        "number": "Bab 2",
        "title": "Teduh di Senja Hari",
        "bgm": "story_warm",
        "beats": [
            {
                "id": "b1",
                "image": "assets/stories/ch2_scene1_mosque_dusk.png",
                "camera": "zoom_in_slow",
                "speaker": "Narator",
                "speakerType": "narrator",
                "text": "Langit senja memeluk kubah Masjid Al-Harmoni. Angin sore berembus pelan, membuat hiruk-pikuk kota mendadak terasa tenang."
            },
            {
                "id": "b2",
                "image": "assets/stories/ch2_scene2_ustadz_{gender}.png",
                "camera": "pan_right",
                "speaker": "Ustadz Farhan",
                "speakerType": "npc",
                "text": "Assalamu'alaikum, {player}. Alhamdulillah, adem sekali rasanya lihat anak muda seusiamu menyempatkan singgah ke masjid di sore hari."
            },
            {
                "id": "b3",
                "image": "assets/stories/ch2_scene2_ustadz_{gender}.png",
                "speaker": "{player}",
                "speakerType": "player",
                "text": "Wa'alaikumussalam, Ustadz Farhan. Di sini tenang banget rasanya. Kadang aku suka overthinking sendiri mikirin nilai, tabungan, sama masa depan habis lulus."
            },
            {
                "id": "b4",
                "image": "assets/stories/ch2_scene2_ustadz_{gender}.png",
                "speaker": "Ustadz Farhan",
                "speakerType": "npc",
                "text": "Wajar banget, Nak. Tugas kita memang ikhtiar maksimal — belajar sungguh-sungguh, jaga badan, kelola uang dengan amanah. Tapi sisanya, serahkan lewat doa biar hatimu nggak terlalu berat."
            },
            {
                "id": "b5",
                "image": "assets/stories/ch2_scene2_ustadz_{gender}.png",
                "speaker": "Ustadz Farhan",
                "speakerType": "npc",
                "text": "Kapan pun kamu mampir ke Masjid Al-Harmoni, silakan berdoa dengan tenang. Mau mohon kelancaran ilmu biar 3 latihanmu berlipat ganda, atau mohon kelapangan rezeki keluarga, pintunya selalu terbuka."
            },
            {
                "id": "b6",
                "image": "assets/stories/ch2_scene2_ustadz_{gender}.png",
                "speaker": "{player}",
                "speakerType": "player",
                "text": "Makasih banyak ya Ustadz, dengerin Ustadz rasanya beban di kepala langsung turun setengahnya...",
                "choices": [
                    {
                        "text": "\"InsyaAllah aku bakal terus jaga keseimbangan usaha dan doa, Ustadz.\"",
                        "effects": {"stats": {"finansial": 2}, "affinity": {"npc_ustadz_farhan": 15}},
                        "reply": {"speaker": "Ustadz Farhan", "text": "MasyaAllah, semoga setiap langkahmu dimudahkan dan penuh berkah ya, Nak."}
                    }
                ]
            }
        ]
    },

    "ch3_kelulusan.json": {
        "id": "ch3_kelulusan",
        "number": "Bab 3",
        "title": "Gerbang Masa Depan",
        "bgm": "story_emotional",
        "beats": [
            {
                "id": "b1",
                "image": "assets/stories/ch3_scene1_graduation_{gender}.png",
                "camera": "zoom_in_slow",
                "speaker": "Narator",
                "speakerType": "narrator",
                "text": "Hari yang ditunggu akhirnya datang juga! Pengumuman kelulusan SMA Negeri 1 berkumandang di bawah langit cerah Kota Harmoni — kamu resmi LULUS dan kini berusia 18 tahun!"
            },
            {
                "id": "b2",
                "image": "assets/stories/ch3_scene1_graduation_{gender}.png",
                "speaker": "Ibu",
                "speakerType": "npc",
                "text": "Selamat lulus, Nak {player}! Ibu terharu banget lihat kamu tumbuh makin dewasa, makin jago banyak hal, dan udah pintar ngatur keuangan sendiri."
            },
            {
                "id": "b3",
                "image": "assets/stories/ch3_scene1_graduation_{gender}.png",
                "speaker": "Ayah",
                "speakerType": "npc",
                "text": "Mulai hari ini, Distrik Timur Kota Harmoni terbuka lebar buatmu! Semua kemampuan yang kamu bangun selama SMA sekarang siap jadi tiket buat beasiswa kuliah atau karier impianmu."
            },
            {
                "id": "b4",
                "image": "assets/stories/ch3_scene1_graduation_{gender}.png",
                "speaker": "Budi",
                "speakerType": "npc",
                "text": "Woy selamat lulus {player}!! Kita berhasil menaklukkan SMA! Sekarang waktunya pilih jalur: mau Kuliah sambil kerja part-time atau langsung Kerja full-time — plus pilih Kos atau Apartemen sendiri!"
            },
            {
                "id": "b5",
                "image": "assets/stories/ch3_scene2_newchapter_{gender}.png",
                "camera": "zoom_out_slow",
                "speaker": "{player}",
                "speakerType": "player",
                "text": "Akhirnya babak baru hidupku beneran dimulai. Universitas Harmoni, Gedung Perkantoran, Rumah Kos, sampai Apartemen Studio — semuanya sekarang ada di depan mata!"
            },
            {
                "id": "b6",
                "image": "assets/stories/ch3_scene2_newchapter_{gender}.png",
                "speaker": "Narator",
                "speakerType": "narrator",
                "text": "Buka aplikasi Karier & Hunian di HP-mu kapan saja untuk menentukan jalur Pasca-SMA dan tempat tinggalmu. Petualangan hidup sesungguhnya baru saja dimulai!"
            }
        ]
    }
}


def main():
    for fname, data in DIALOGUES.items():
        write_json(DLG / fname, data)
    for fname, data in STORIES.items():
        write_json(STORY / fname, data)
    print(f"Done: {len(DIALOGUES)} NPC dialogues + {len(STORIES)} story chapters upgraded!")


if __name__ == "__main__":
    main()
