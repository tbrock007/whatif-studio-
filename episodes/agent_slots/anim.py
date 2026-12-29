"""render entry point: the slot scene of agent episode 1"""
import os,sys; f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../agent_ep1/slots/anim.py'); os.execv(sys.executable,[sys.executable,f]+sys.argv[1:])
