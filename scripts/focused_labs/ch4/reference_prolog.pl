% ============ release ============
tests :- lint, unit.            % the tests pass if lint passes and the unit tests pass
merge :- tests, review.         % we may merge if the tests pass and the review is approved
deploy :- merge, \+ freeze.     % we deploy if we may merge and freeze cannot be proved

% ============ courses ============
needs(C, P) :- requires(C, P).                  % base case: a direct requirement
needs(C, P) :- requires(C, M), needs(M, P).     % recursive case: a requirement of a requirement

missing(S, C, P) :- needs(C, P), \+ passed(S, P).

% ============ alarm ============
joint(A, P) :-
    variables(Vs),
    product(Vs, A, P).

product([], _, 1.0).
product([V|Vs], A, P) :-
    member(V-X, A),                 % the value X of V in the assignment
    prob(V, X, A, PV),              % P(V = X | its parents)
    product(Vs, A, Rest),
    P is PV * Rest.

enumeration_ask(X, E, [t-PT, f-PF]) :-
    variables(Vs),
    findall(V, (member(V, Vs), V \== X, \+ member(V-_, E)), Hidden),
    sum_joint([X-t|E], Hidden, St),
    sum_joint([X-f|E], Hidden, Sf),
    PT is St / (St + Sf),           % normalise
    PF is Sf / (St + Sf).

sum_joint(Known, Hidden, S) :-      % the sum of the joint over every assignment of the hidden variables
    findall(P, (assign(Hidden, H), append(Known, H, A), joint(A, P)), Ps),
    sum_list(Ps, S).
