"""render entry point: the lobby scene of agent episode 2"""
import os,sys; os.environ["SCENE"]="lobby"; f=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../agent_ep2/anim.py"); os.execv(sys.executable,[sys.executable,f]+sys.argv[1:])
