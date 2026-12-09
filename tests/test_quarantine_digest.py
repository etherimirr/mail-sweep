

def test_flattened_digest_lists_every_held_hiring_row():
    from mailsweep.classify import held_hiring_mail
    text = ("Low Priority Mail donotreply@match.indeed.com Dec 08 11:19 PM Product Engineer, Finetuning @ Anthropic "
            "Release Release Allow Sender Allow Sender Block Sender Block Sender shein@email.us.shein.com Dec 08 10:39 PM "
            "New Arrivals Are Heating up Release Release Allow Sender clera@getclera.com Dec 08 09:58 PM "
            "Updates on your Marv Labs and AI Evals applicat... Release Release Allow Sender "
            "AMD_Careers_noreply@amd.com Dec 08 03:06 PM AMD Application: 2026-93894 - Distributed Syste... Release Release")
    senders = [s for s, _, _ in held_hiring_mail(text)]
    assert "clera@getclera.com" in senders
    assert "AMD_Careers_noreply@amd.com" in senders
    assert "shein@email.us.shein.com" not in senders
