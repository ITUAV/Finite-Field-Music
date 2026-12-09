%************************************************************************%
%*                    Composing Music via Finite Music                          *%
%*                    Programmed By Mohammed Al-Rawi
%                      CS Dept.
 %                       Jordan University
%                       May 26, 2007
%************************************************************************%
%************************************************************************                            %
%*      This function gets and  compose a musical note using Finite Field                       %
%*      algorithm . 
%************************************************************************                             %

function OutMidi = FiniteFieldMusic(fname)

if(nargin==0)       
         fname = 'D:\My Programs\MUSIC  projects\Midi  Notes\ship wreck.mid';
       %   fname = '.\Midi  Notes\test.mid'; 
     %      fname = '.\Midi  Notes\ShubertTest.mid';
end

MaxBeat =0.5;
ReverseAll = false;
p = 31;
k=11;

midi = readmidi(fname);     % reads the midi file to be used as the style to follow in the fitness funciton
TempSize=size(midi);
NoOfTones  = TempSize(1); % the number of rows of note matrix in the music midi file to be used as a fitness
ToneRow = midi(:,4);
ToneStart = min(ToneRow);
ToneRow = ToneRow - ToneStart +1
Z = zeros(p*NoOfTones,1);  % to contain the finite field result
BeatPitch = MaxBeat*ones(p*NoOfTones, 2);

ind = 0;
for Xai = 0:p-1
        Z(ind+1:ind+NoOfTones) = mod(Xai +round(ToneRow*k), p);     
        BeatPitch(ind+1:ind+NoOfTones)= midi(:,2);
        ind = ind +NoOfTones;
end

if(ReverseAll)
    Z= Z(p*NoOfTones:-1:1);
end
% an m rows by 2 columns matrix, the first column should contain the beat,
% while the second column shoud contain the the pitch values


BeatPitch(:,2)=Z;
BeatPitch(:,2)=ToneStart+BeatPitch(:,2);  % since ToneRow is already increased by 1
OutMidi = ConvertBeatAndPitchToMiDi(BeatPitch);

end     %end 